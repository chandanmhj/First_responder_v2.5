from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RepositorySmoke(unittest.TestCase):
    def test_document_heads(self):
        from html.parser import HTMLParser

        class Head(HTMLParser):
            def handle_starttag(self, tag, attrs):
                if tag == "meta":
                    attributes = dict(attrs)
                    keys.append(attributes.get("name") or attributes.get("property"))
                elif tag == "title":
                    keys.append(tag)

        for path in ['frontend/index.html']:
            with self.subTest(path=path):
                keys = []
                source = (ROOT / path).read_text(encoding="utf8")
                Head().feed(source.split("</head>")[0])
                required = ['title', 'robots'] if path == 'raw_design.html' else ['title', 'description', 'og:title', 'og:description']
                for key in required:
                    self.assertEqual(keys.count(key), 1, key)

    def test_python_sources_compile(self):
        for relative in (
            'api/index.py',
            'backend/app/__init__.py',
            'backend/app/api/__init__.py',
            'backend/app/api/deps.py',
            'backend/app/api/routes/__init__.py',
            'backend/app/api/routes/chat.py',
            'backend/app/api/routes/health.py',
            'backend/app/api/routes/hospitals.py',
            'backend/app/api/routes/incidents.py',
            'backend/app/api/routes/me.py',
            'backend/app/api/routes/media.py',
            'backend/app/api/routes/scenarios.py',
            'backend/app/api/routes/sessions.py',
            'backend/app/api/routes/telegram.py',
            'backend/app/api/routes/vision.py',
            'backend/app/api/routes/voice.py',
            'backend/app/config.py',
            'backend/app/core/__init__.py',
            'backend/app/core/errors.py',
            'backend/app/core/logging.py',
            'backend/app/core/rate_limit.py',
            'backend/app/core/security.py',
            'backend/app/db/__init__.py',
            'backend/app/db/repositories.py',
            'backend/app/db/supabase_client.py',
            'backend/app/main.py',
            'backend/app/schemas/__init__.py',
            'backend/app/schemas/chat.py',
            'backend/app/schemas/handover.py',
            'backend/app/schemas/hospital.py',
            'backend/app/schemas/incident.py',
            'backend/app/schemas/media.py',
            'backend/app/schemas/session.py',
            'backend/app/schemas/vision.py',
            'backend/app/schemas/voice.py',
            'backend/app/services/__init__.py',
            'backend/app/services/conversation/__init__.py',
            'backend/app/services/conversation/chat_service.py',
            'backend/app/services/conversation/intent_router.py',
            'backend/app/services/conversation/quick_replies.py',
            'backend/app/services/conversation/roles.py',
            'backend/app/services/conversation/smalltalk.py',
            'backend/app/services/conversation/step_manager.py',
            'backend/app/services/handover/__init__.py',
            'backend/app/services/handover/isbar_report.py',
            'backend/app/services/handover/timeline.py',
            'backend/app/services/hospital_bot.py',
            'backend/app/services/hospitals/__init__.py',
            'backend/app/services/hospitals/facility_matching.py',
            'backend/app/services/hospitals/finder.py',
            'backend/app/services/media/__init__.py',
            'backend/app/services/media/signed_urls.py',
            'backend/app/services/media/step_media_resolver.py',
            'backend/app/services/notify.py',
            'backend/app/services/rag/__init__.py',
            'backend/app/services/rag/abstention.py',
            'backend/app/services/rag/chunking.py',
            'backend/app/services/rag/citations.py',
            'backend/app/services/rag/embeddings.py',
            'backend/app/services/rag/generation.py',
            'backend/app/services/rag/ingestion.py',
            'backend/app/services/rag/pipeline.py',
            'backend/app/services/rag/prompting.py',
            'backend/app/services/rag/query_understanding.py',
            'backend/app/services/rag/reranking.py',
            'backend/app/services/rag/retrieval.py',
            'backend/app/services/safety/__init__.py',
            'backend/app/services/safety/disclaimers.py',
            'backend/app/services/safety/emergency_triage.py',
            'backend/app/services/safety/guardrails.py',
            'backend/app/services/scenarios/__init__.py',
            'backend/app/services/scenarios/composer.py',
            'backend/app/services/scenarios/loader.py',
            'backend/app/services/scenarios/scenario_router.py',
            'backend/app/services/telegram_bot.py',
            'backend/app/services/vision/__init__.py',
            'backend/app/services/vision/animal_identification.py',
            'backend/app/services/vision/image_understanding.py',
            'backend/app/services/vision/video_frames.py',
            'backend/app/services/voice/__init__.py',
            'backend/app/services/voice/stt.py',
            'backend/app/services/voice/tts.py',
            'backend/app/services/voice/vad_endpointing.py',
            'backend/app/state.py',
            'backend/tests/conftest.py',
            'backend/tests/integration/__init__.py',
            'backend/tests/integration/test_api.py',
            'backend/tests/integration/test_v25_guidance.py',
            'backend/tests/unit/__init__.py',
            'backend/tests/unit/test_clean_hospitals.py',
            'backend/tests/unit/test_groq.py',
            'backend/tests/unit/test_hospitals.py',
            'backend/tests/unit/test_rag.py',
            'backend/tests/unit/test_router.py',
            'backend/tests/unit/test_scenarios.py',
            'backend/tests/unit/test_vision_safety.py',
            'evaluation/rag_eval/__init__.py',
            'evaluation/rag_eval/cli.py',
            'evaluation/rag_eval/config.py',
            'evaluation/rag_eval/datasets.py',
            'evaluation/rag_eval/metrics/__init__.py',
            'evaluation/rag_eval/metrics/efficiency.py',
            'evaluation/rag_eval/metrics/generation.py',
            'evaluation/rag_eval/metrics/retrieval.py',
            'evaluation/rag_eval/metrics/safety.py',
            'evaluation/rag_eval/metrics/statistics.py',
            'evaluation/rag_eval/reporting/__init__.py',
            'evaluation/rag_eval/reporting/figures.py',
            'evaluation/rag_eval/reporting/report_builder.py',
            'evaluation/rag_eval/runner.py',
            'evaluation/rag_eval/runner_utils.py',
            'evaluation/rag_eval/variants/__init__.py',
            'scripts/build_corpus.py',
            'scripts/build_knowledge_base.py',
            'scripts/clean_hospitals.py',
            'scripts/expand_scenarios.py',
            'scripts/upload_media_to_supabase.py',
        ):
            with self.subTest(path=relative):
                compile((ROOT / relative).read_bytes(), relative, "exec")

    def test_frontend_package_json_scripts(self):
        import json

        manifest = json.loads((ROOT / "frontend/package.json").read_text())
        self.assertTrue(manifest["scripts"]["build"].strip())
        self.assertTrue(manifest.get("dependencies") or manifest.get("devDependencies"))


if __name__ == "__main__":
    unittest.main()
