"""
Offline unit tests (no network): config, search, cache and Flask routes.

Run: python -m pytest tests/test_core.py
"""

import io
import json
import os
import sys
from types import SimpleNamespace

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'chat_ui'))

from rag_config import RAGConfig  # noqa: E402
from rag_application import RAGApplication  # noqa: E402


class FakeEmbeddings:
    """Returns a fixed vector per query text and counts calls."""

    def __init__(self, vectors):
        self.vectors = vectors
        self.calls = 0

    def create(self, model, input):
        self.calls += 1
        return SimpleNamespace(data=[SimpleNamespace(embedding=self.vectors[t]) for t in input])


def make_app(tmp_path, provider='openrouter', store=None, vectors=None):
    os.environ['OPENROUTER_API_KEY'] = 'test-key'
    docs = tmp_path / 'docs'
    docs.mkdir(parents=True, exist_ok=True)
    config = RAGConfig(
        provider=provider,
        openrouter_api_key='test-key',
        docs_folder=str(docs),
        vector_store_path=str(tmp_path / 'vs' / 'store.json'),
        cache_dir=str(tmp_path / 'cache'),
        verbose=False,
    )
    rag = RAGApplication(config)
    rag.client = SimpleNamespace(embeddings=FakeEmbeddings(vectors or {}))
    if store is not None:
        os.makedirs(os.path.dirname(config.vector_store_path), exist_ok=True)
        with open(config.vector_store_path, 'w') as f:
            json.dump(store, f)
        assert rag.load_vector_store()
    return rag


STORE = [
    {"text": "chat", "embedding": [1.0, 0.0], "metadata": {"source": "a.pdf"}},
    {"text": "chien", "embedding": [0.0, 1.0], "metadata": {"source": "b.pdf"}},
    {"text": "mix", "embedding": [1.0, 1.0], "metadata": {"source": "c.pdf"}},
]


# ---------------------------------------------------------------- config

def test_default_paths_are_absolute_and_point_to_knowledge_base(monkeypatch):
    monkeypatch.delenv('DOCS_FOLDER', raising=False)
    config = RAGConfig.from_env('openrouter')
    assert config.docs_folder == os.path.join(ROOT, 'knowledge_base')
    assert os.path.isabs(config.vector_store_path)
    assert config.vector_store_path.endswith('cloud_store.json')


def test_cloud_model_override_does_not_leak_into_ollama(monkeypatch):
    monkeypatch.setenv('EMBEDDING_MODEL', 'text-embedding-3-large')
    monkeypatch.setenv('API_BASE', 'https://example.invalid/v1')
    local = RAGConfig.from_env('ollama')
    assert local.embedding.model == 'nomic-embed-text'
    assert 'example.invalid' not in local.api_base
    assert local.vector_store_path.endswith('local_store.json')
    assert RAGConfig.from_env('openrouter').embedding.model == 'text-embedding-3-large'


def test_from_env_provider_argument_does_not_touch_environ(monkeypatch):
    monkeypatch.setenv('AI_PROVIDER', 'openrouter')
    assert RAGConfig.from_env('ollama').provider == 'ollama'
    assert os.environ['AI_PROVIDER'] == 'openrouter'


# ---------------------------------------------------------------- search

def test_vectorized_search_ranks_and_applies_threshold(tmp_path):
    rag = make_app(tmp_path, store=STORE, vectors={"q": [1.0, 0.0]})
    rag.config.use_cache = False
    results = rag.search("q", top_k=5)
    texts = [t for _, t, _ in results]
    assert texts == ["chat", "mix"]  # "chien" has similarity 0 < 0.3
    assert results[0][0] == pytest.approx(1.0)
    assert results[1][0] == pytest.approx(0.7071, abs=1e-3)


def test_empty_store_returns_no_results_without_api_call(tmp_path):
    rag = make_app(tmp_path, store=[], vectors={})
    assert rag.search("q") == []
    assert rag.ask("q")['sources'] == []
    assert rag.client.embeddings.calls == 0


def test_dimension_mismatch_is_reported(tmp_path):
    rag = make_app(tmp_path, store=STORE, vectors={"q": [1.0, 0.0, 0.0]})
    rag.config.use_cache = False
    with pytest.raises(ValueError, match="dimension mismatch"):
        rag.search("q")


# ---------------------------------------------------------------- cache

def test_cache_key_depends_on_provider_model_and_expansion(tmp_path):
    cloud = make_app(tmp_path / 'c', provider='openrouter')
    local = make_app(tmp_path / 'l', provider='ollama')
    assert cloud._generate_query_hash("q", 5) != local._generate_query_hash("q", 5)
    assert cloud._generate_query_hash("q", 5, False) != cloud._generate_query_hash("q", 5, True)


def test_cache_hit_returns_tuples_and_skips_embedding(tmp_path):
    rag = make_app(tmp_path, store=STORE, vectors={"q": [1.0, 0.0]})
    first = rag.search("q")
    rag2 = make_app(tmp_path, store=STORE, vectors={"q": [1.0, 0.0]})  # reloads cache from disk
    second = rag2.search("q")
    assert rag2.client.embeddings.calls == 0
    assert second == first
    assert all(isinstance(r, tuple) for r in second)


def test_rebuild_clears_query_cache(tmp_path, monkeypatch):
    import rag_system

    class FakeBuilder:
        def __init__(self, **kwargs):
            pass

        def extract_save_vector_store(self, kb_folder, path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w') as f:
                json.dump(STORE, f)

    monkeypatch.setattr(rag_system, 'VectorStore', FakeBuilder)
    rag = make_app(tmp_path, store=STORE, vectors={"q": [1.0, 0.0]})
    rag.search("q")
    cache_file = tmp_path / 'cache' / 'query_cache.json'
    assert cache_file.exists()

    system = rag_system.RAGSystem(rag.config)
    assert system.build_vector_store(rebuild=True, silent=True)
    assert not cache_file.exists()


def test_failed_build_records_error(tmp_path, monkeypatch):
    import rag_system

    class BrokenBuilder:
        def __init__(self, **kwargs):
            pass

        def extract_save_vector_store(self, kb_folder, path):
            raise ConnectionError("Ollama is not running")

    monkeypatch.setattr(rag_system, 'VectorStore', BrokenBuilder)
    rag = make_app(tmp_path, provider='ollama')
    system = rag_system.RAGSystem(rag.config)
    assert system.build_vector_store(rebuild=True, silent=True) is False
    assert "Ollama is not running" in system.last_error


# ---------------------------------------------------------------- flask app

@pytest.fixture
def flask_app(tmp_path, monkeypatch):
    monkeypatch.setenv('ENABLE_RAG', '0')
    monkeypatch.setenv('DOCS_FOLDER', str(tmp_path / 'kb'))
    import app as app_module

    built = []

    class FakeRAG:
        def __init__(self, provider, fail_build=False):
            self.config = SimpleNamespace(provider=provider)
            self.fail_build = fail_build
            self.last_error = None

        def build_vector_store(self, rebuild=False, silent=False):
            built.append(self.config.provider)
            if self.fail_build:
                self.last_error = "ollama down"
                return False
            return True

        def initialize(self, rebuild=False):
            return True

    state = {'fail_local': False}
    monkeypatch.setattr(
        app_module, 'make_rag',
        lambda p: FakeRAG(p, fail_build=state['fail_local'] and p == 'ollama'))
    app_module.app.config.update(RAG_ENABLED=True, RAG_READY=True,
                                 RAG_INSTANCE=FakeRAG(app_module.CLOUD_PROVIDER))
    yield app_module, app_module.app.test_client(), built, state, tmp_path / 'kb'
    app_module.app.config.update(RAG_ENABLED=False, RAG_READY=False, RAG_INSTANCE=None)


def test_delete_reindexes_both_providers(flask_app):
    app_module, client, built, _, kb = flask_app
    kb.mkdir()
    (kb / 'doc.txt').write_text('hello')
    resp = client.post('/api/sources/delete', json={'filename': 'doc.txt'})
    assert resp.get_json()['status'] == 'success'
    assert sorted(built) == sorted([app_module.CLOUD_PROVIDER, 'ollama'])
    assert not (kb / 'doc.txt').exists()


def test_upload_reports_partial_when_local_index_fails(flask_app):
    _, client, _, state, kb = flask_app
    state['fail_local'] = True
    resp = client.post('/api/upload', data={'file': (io.BytesIO(b'hi'), 'notes.txt')},
                       content_type='multipart/form-data')
    data = resp.get_json()
    assert data['status'] == 'partial'
    assert any('ollama down' in w for w in data['warnings'])
    assert (kb / 'notes.txt').exists()


def test_mode_routes_work_without_rag_instance(flask_app):
    app_module, client, _, _, _ = flask_app
    app_module.app.config['RAG_INSTANCE'] = None
    assert client.get('/api/settings/mode').get_json()['mode'] == 'cloud'


def test_switch_mode_does_not_mutate_environ(flask_app, monkeypatch):
    _, client, _, _, _ = flask_app
    monkeypatch.setenv('AI_PROVIDER', 'openrouter')
    resp = client.post('/api/settings/mode', json={'mode': 'local'})
    assert resp.status_code == 200
    assert os.environ['AI_PROVIDER'] == 'openrouter'
    assert client.get('/api/settings/mode').get_json()['mode'] == 'local'
