#!/usr/bin/env python3
"""Import the pinned Artico Social Fluency release, retaining Sou-specific routes and data."""
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = "7f549d0ce07c38817a031989cb83e77722a0cbd8"
STAMP = ROOT / ".cache/sou-social-upstream" / PIN
DIGEST = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
SOCIAL = ROOT / "src/web/social-fluency"
if STAMP.is_file() and STAMP.read_text() == DIGEST and (SOCIAL / "SocialFluencyLesson.tsx").is_file() and (ROOT / "public/social-fluency/lessons/lesson-145.json").is_file():
    print("Pinned Social Fluency already imported.")
    raise SystemExit(0)

def run(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True)

def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        shutil.copy2(src, dst)

def edit(relative, replacements):
    path = SOCIAL / relative
    text = path.read_text(encoding="utf-8")
    for before, after in replacements:
        if before not in text:
            raise RuntimeError(f"Upstream patch mismatch: {relative}: {before[:90]}")
        text = text.replace(before, after)
    path.write_text(text, encoding="utf-8")

with tempfile.TemporaryDirectory(prefix="sou-artico-") as temp:
    source = Path(temp)
    run(source, "init", "-q")
    run(source, "remote", "add", "origin", "https://github.com/thisizkavi-lab/artico-web.git")
    run(source, "config", "remote.origin.promisor", "true")
    run(source, "config", "remote.origin.partialclonefilter", "blob:none")
    run(source, "fetch", "--depth=1", "--filter=blob:none", "origin", PIN)
    run(source, "sparse-checkout", "init", "--no-cone")
    run(source, "sparse-checkout", "set", "--no-cone", "/src/web/social-fluency/", "/src/web/recordedCourseAudio.ts", "/public/social-fluency/", "/public/models/studio/", "/public/audio/artico-course/v1/")
    run(source, "checkout", "--detach", "FETCH_HEAD")
    actual = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip()
    if actual != PIN:
        raise RuntimeError("Wrong upstream revision")
    for relative in ("src/web/social-fluency", "src/web/recordedCourseAudio.ts", "public/social-fluency", "public/models/studio"):
        copy(source / relative, ROOT / relative)
    media = Path("public/audio/artico-course/v1")
    indexes = sorted((source / media / "index").glob("lesson-*.json"))
    if len(indexes) != 145:
        raise RuntimeError(f"Expected 145 audio indexes, found {len(indexes)}")
    vocab_indexes = sorted((source / media / "index").glob("vocab-*.json"))
    if len(vocab_indexes) != 78:
        raise RuntimeError(f"Expected 78 vocabulary audio indexes, found {len(vocab_indexes)}")
    indexes += vocab_indexes
    clips = set()
    lookup = {}
    for index in indexes:
        copy(index, ROOT / media / "index" / index.name)
        data = json.loads(index.read_text(encoding="utf-8"))
        for key, entry in data["clips"].items():
            if index.name.startswith("vocab-"):
                lookup.setdefault(key, entry)
            lookup.setdefault(entry[0], entry)
            clip = entry[1]
            if not re.fullmatch(r"clips/[A-Za-z0-9_./-]+\.mp3", clip) or ".." in Path(clip).parts:
                raise RuntimeError(f"Unexpected recording path: {clip}")
            clips.add(clip)
    (ROOT / media / 'index' / 'all-recorded-text.json').write_text(json.dumps({'schema': 1, 'complete': True, 'clips': lookup}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for clip in sorted(clips):
        copy(source / media / clip, ROOT / media / clip)
    for i in range(1, 146):
        if not (ROOT / f"public/social-fluency/lessons/lesson-{i}.json").is_file():
            raise RuntimeError(f"Missing social lesson {i}")
    print(f"Imported 145 lessons, {len(clips)} recordings and studio assets.")

edit("SocialFluencyLesson.tsx", [
    ("const { activeLanguage } = useLanguage();", "const { language: activeLanguage } = useLanguage();"),
    ("#/lesson/"+chr(36)+"{VOCABULARY_CHAPTER_ID}/study", "#/lesson/98/study"),
    ("Chapter {VOCABULARY_CHAPTER_ID}", "Chapter 98"),
])
edit("lib/route.ts", [
    ("head === 'lesson'", "head === 'social'"),
    ("#/lesson/", "#/social/"),
    (r"^#\/?lesson\b", r"^#\/?social\b"),
])
# This store is intentionally distinct from both main Artico and the old Sou curriculum.
store = SOCIAL / "lib/store.ts"
store_text = store.read_text(encoding="utf-8")
store_text = re.sub(r"artico-web-en:v(\d+)", r"sou.english.social.v\1", store_text)
store.write_text(store_text, encoding="utf-8")
edit("components/PracticeLessonView.tsx", [
    ("import { stopSpeech }", "import { CourseMemory, useActivityValue } from '../../CourseMemory';\nimport { stopSpeech }"),
    ("    isPhraseSaved,\n", "    isPhraseSaved: storeIsPhraseSaved,\n"),
    ("  } = useLearnerStore();\n\n  const phrases = lesson.practicePhrases;", "  } = useLearnerStore();\n\n  const phrases = lesson.practicePhrases;\n  const memory = React.useContext(CourseMemory);\n  const isPhraseSaved = (id: string) => memory ? memory.savedIds.has('sf2:' + lesson.lessonNumber + ':' + id) : storeIsPhraseSaved(id);"),
    ("useState<boolean>(initialSession.active)", "useActivityValue('sf2-' + lesson.lessonNumber + '-session-active', initialSession.active, (v: unknown) => typeof v === 'boolean')"),
    ("useState<string[]>(\n    initialSession.phraseIds\n  )", "useActivityValue('sf2-' + lesson.lessonNumber + '-session-ids', initialSession.phraseIds, (v: unknown) => Array.isArray(v) && v.every(id => phraseById.has(id)))"),
    ("useState<number>(\n    initialSession.startIndex\n  )", "useActivityValue('sf2-' + lesson.lessonNumber + '-session-index', initialSession.startIndex, (v: unknown) => typeof v === 'number' && Number.isInteger(v) && v >= 0 && v < 500)"),
    ("    if (lastRouteKeyRef.current === routeKey) {", "    if (lastRouteKeyRef.current === routeKey) {"),
    ("    setSessionRunKey((k) => k + 1);\n  }, [lesson, initialLineId, practiceSelectedByLesson]);", "    setSessionRunKey((k) => k + 1);\n  }, [lesson, initialLineId, practiceSelectedByLesson]);\n\n  useEffect(() => {\n    if (initialLineId && initialSession.active) {\n      setSessionPhraseIds(initialSession.phraseIds);\n      setSessionStartIndex(initialSession.startIndex);\n      setSessionActive(true);\n    }\n  }, [initialLineId]);"),
    ("      toggleSavedPhrase(phraseId);", "      if (!onSyncSave) toggleSavedPhrase(phraseId);"),
    ("          initialIndex={sessionStartIndex}", "          initialIndex={sessionStartIndex}\n          onIndexChange={setSessionStartIndex}"),
])
edit("components/practice/PracticeFocusSession.tsx", [
    ("artico-practice-speed:v1", "sou.english.social.speed.v1"),
    ("  initialIndex?: number;", "  initialIndex?: number;\n  onIndexChange?: (index: number) => void;"),
    ("  initialIndex = 0,", "  initialIndex = 0,\n  onIndexChange,"),
    ("setIndex((prev) => Math.max(0, prev - 1));", "setIndex(index - 1);\n    onIndexChange?.(index - 1);"),
    ("}, [index, stopAllAudio]);", "}, [index, stopAllAudio, onIndexChange]);"),
    ("setIndex((prev) => prev + 1);", "setIndex(index + 1);\n      onIndexChange?.(index + 1);"),
    ("}, [index, lessonNumber, onPracticed, sessionItems.length, stopAllAudio]);", "}, [index, lessonNumber, onPracticed, sessionItems.length, stopAllAudio, onIndexChange]);"),
    ("#/lesson/", "#/social/"),
])
edit("components/practice/ScenarioCheckQuiz.tsx", [
    ("import type { SituationalQuestion", "import { useActivityValue } from '../../../CourseMemory';\nimport type { SituationalQuestion"),
    ("useState(0);", "useActivityValue('sf2-' + lessonNumber + '-quiz-index', 0, (v: unknown) => typeof v === 'number' && Number.isInteger(v) && v >= 0 && v < Math.max(1, questions.length));"),
    ("useState<Record<number, number>>({});", "useActivityValue('sf2-' + lessonNumber + '-quiz-answers', {}, (v: unknown) => !!v && typeof v === 'object' && !Array.isArray(v));"),
    ("useState(false);", "useActivityValue('sf2-' + lessonNumber + '-quiz-finished', false, (v: unknown) => typeof v === 'boolean');"),
    ("  useEffect(() => {\n    setCurrentIndex(0);\n    setAnswersByIdx({});\n    setFinished(false);\n  }, [lessonNumber, questions]);", ""),
])
# Sou presents the authored scene above actual text messages, not as spoken dialogue.
edit("components/study/PhrasesInActionPlayer.tsx", [
    ("if (textMessage || !scene || typeof window.WebGL2RenderingContext === 'undefined') return;", "if (!scene || typeof window.WebGL2RenderingContext === 'undefined') return;"),
    ("{!textMessage && mount3DStage && (", "{mount3DStage && ("),
    ("isSpeechActive={isSpeechActive}", "isSpeechActive={!textMessage && isSpeechActive}"),
    ("turnProgress={isSpeechActive ? liveTurnFrac : null}", "turnProgress={!textMessage && isSpeechActive ? liveTurnFrac : null}"),
])
edit("components/study/stage3d/sceneMedium.ts", [
    ("(id?:string): 'phone'|'video'|undefined => id && PHONE_SCENES.has(id)", "(id?:string): 'text'|'phone'|'video'|undefined => id && TEXT_MESSAGE_SCENES.has(id) ? 'text' : id && PHONE_SCENES.has(id)"),
])
edit("components/study/stage3d/environments3d.ts", [
    ("remoteMedium?: 'phone'|'video';", "remoteMedium?: 'text'|'phone'|'video';"),
])
message_css = SOCIAL / 'components/study/phrases-in-action-player.css'
message_css.write_text(message_css.read_text(encoding='utf-8') + "\n/* Text conversations keep the written thread and use their authored split-room\n   scene for context. The visual occupies no layout space until it is ready;\n   audio and message controls remain usable on devices without WebGL. */\n.pia-scene-world.is-text-message .pia-stage3d-mount {\n  position: absolute;\n  inset: 0 0 auto;\n  width: 100%;\n  height: clamp(350px, 42vw, 452px);\n}\n.pia-scene-world.is-text-message .pia-stage3d-mount.is-ready {\n  position: relative;\n  inset: auto;\n}\n@media (max-width: 680px) {\n  .pia-scene-world.is-text-message .pia-stage3d-mount {\n    height: 330px;\n  }\n}\n", encoding='utf-8')

# Only rewritten Social Fluency links; the old lesson URLs and vocabulary retain their meaning.
for path in SOCIAL.rglob("*"):
    if path.suffix not in (".ts", ".tsx", ".js", ".jsx"):
        continue
    text = path.read_text(encoding="utf-8")
    if "#/lesson/" in text and path.name != "SocialFluencyLesson.tsx":
        path.write_text(text.replace("#/lesson/", "#/social/"), encoding="utf-8")
STAMP.parent.mkdir(parents=True, exist_ok=True)
STAMP.write_text(DIGEST)
print("Sou routing and local practice persistence patched.")
