#!/usr/bin/env python3
import argparse
import re
from dataclasses import dataclass
from html import escape
from pathlib import Path
from urllib.parse import urlencode

try:
    from .sync import CATEGORIES, ROOT, read_local, write_if_changed
except ImportError:
    from sync import CATEGORIES, ROOT, read_local, write_if_changed

TOOL = "https://freebeat.ai/seedance-ai-video-generator"
REPO = "https://github.com/freebeatfit/awesome-seedance-2-prompts"
SISTER_REPO = "https://github.com/freebeatfit/awesome-happywan-prompts"
FLASH_REPO = "https://github.com/freebeatfit/awesome-seedance-2-5-flash-prompts"
README_LIMIT = 512_000
PUBLIC_LISTS = {
    "ByteDance Seed": "https://seed.bytedance.com/en/seedance2_5",
    "ZeroLu": "https://github.com/ZeroLu/awesome-seedance-2.5",
    "APIKO 2.5": "https://github.com/tong0619453646-dev/awesome-seedance-2.5-prompts",
    "APIKO 2.0": "https://github.com/tong0619453646-dev/awesome-seedance-2.0-prompts",
    "LearnPrompt": "https://github.com/LearnPrompt/awesome-seedance",
}


@dataclass(frozen=True)
class Labels:
    language: str
    counts: str
    make: str
    intro: str
    sister: str
    comparison: str
    columns: tuple
    rows: tuple
    contents: str
    categories: tuple
    prompt: str
    full_prompt: str
    try_it: str
    skill: str
    skill_text: str
    add: str
    issue: str
    pull_request: str
    star: str
    credits: str
    credit_text: str


LABELS = {
    "en": Labels(
        "English",
        "{prompts} prompts from {creators} creators, updated daily",
        "Make one now",
        "Seedance 2.0 and **Seedance 2.5** by ByteDance (with faster **Seedance 2.5 Flash**) make "
        "**480p–1080p videos up to 30 seconds with native sound, dialogue, and lip-sync**, taking up to "
        "**50 references** (30 images, 10 videos, 10 audio) across text-to-video, image-to-video, "
        "multi-reference, and video edit/extend modes.",
        f"Sister list: [Awesome Seedance 2.5 Flash Prompts]({FLASH_REPO}) · [Awesome HappyWan Prompts]({SISTER_REPO}).",
        "Copy a prompt vs. one click on Freebeat",
        ("Copy a prompt", "Open it in Freebeat"),
        (
            ("Prompt", "Copy, paste, adjust", "Already filled in, press create"),
            ("References", "Find a tool that takes them", "Text, image, video and audio"),
            ("Frame", "Set it yourself", "21:9 · 16:9 · 4:3 · 1:1 · 3:4 · 9:16 in one tap"),
            ("Music video", "Edit it yourself", "Turn any song into one"),
            ("Start", "New account at every tool", "Up to **1,300 free credits**"),
        ),
        "Contents",
        ("Music Videos & Performance", "Action & Adventure", "Short Films", "Animation & Fantasy",
         "Ads & Fashion", "Dialogue & Comedy", "Everyday Life", "Camera Moves & Effects", "More"),
        "Prompt", "Read the full prompt", "Try on Freebeat",
        "Install as a skill", "Use these prompts in Claude Code or Codex.",
        "Add a prompt", "Submit an issue", "Open a pull request",
        "Star this repo to find it again.",
        "Credits", "Prompts and previews belong to the creators linked on each entry. Thanks to the public lists that led us to their posts.",
    ),
    "pt": Labels(
        "Português",
        "{prompts} prompts de {creators} criadores, com atualização diária",
        "Crie um vídeo agora",
        "O Seedance 2.0 e o **Seedance 2.5** da ByteDance (com a versão rápida **Seedance 2.5 Flash**) criam "
        "**vídeos em 480p–1080p de até 30 segundos com som, diálogo e sincronia labial nativos**, aceitando até "
        "**50 referências** (30 imagens, 10 vídeos e 10 áudios) em texto para vídeo, imagem para vídeo, "
        "múltiplas referências e edição/extensão de vídeo.",
        f"Lista irmã: [Awesome Seedance 2.5 Flash Prompts]({FLASH_REPO}) · [Awesome HappyWan Prompts]({SISTER_REPO}).",
        "Copiar um prompt ou abrir com um clique no Freebeat",
        ("Copie um prompt", "Abra no Freebeat"),
        (
            ("Prompt", "Copie, cole e ajuste", "Já preenchido, é só clicar em criar"),
            ("Referências", "Encontre uma ferramenta que aceite", "Texto, imagem, vídeo e áudio"),
            ("Formato", "Configure você mesmo", "21:9 · 16:9 · 4:3 · 1:1 · 3:4 · 9:16 em um toque"),
            ("Videoclipe", "Edite você mesmo", "Transforme qualquer música em um"),
            ("Início", "Uma conta nova em cada ferramenta", "Até **1.300 créditos grátis**"),
        ),
        "Índice",
        ("Videoclipes e performances", "Ação e aventura", "Curtas-metragens", "Animação e fantasia",
         "Publicidade e moda", "Diálogo e comédia", "Cotidiano", "Movimentos de câmera e efeitos", "Mais"),
        "Prompt", "Leia o prompt completo", "Experimente no Freebeat",
        "Instale como skill", "Use estes prompts no Claude Code ou no Codex.",
        "Adicione um prompt", "Abra uma issue", "Abra um pull request",
        "Dê uma estrela ao repositório para encontrá-lo de novo.",
        "Créditos", "Os prompts e as prévias pertencem aos criadores citados em cada item. Agradecemos às listas públicas que nos levaram às postagens.",
    ),
    "es": Labels(
        "Español",
        "{prompts} prompts de {creators} creadores, con actualizaciones diarias",
        "Crea un vídeo ahora",
        "Seedance 2.0 y **Seedance 2.5** de ByteDance (con la versión rápida **Seedance 2.5 Flash**) crean "
        "**vídeos en 480p–1080p de hasta 30 segundos con sonido, diálogo y sincronización labial nativos**, "
        "con hasta **50 referencias** (30 imágenes, 10 vídeos y 10 audios) en texto a vídeo, imagen a vídeo, "
        "multirreferencia y edición/extensión de vídeo.",
        f"Lista hermana: [Awesome Seedance 2.5 Flash Prompts]({FLASH_REPO}) · [Awesome HappyWan Prompts]({SISTER_REPO}).",
        "Copiar un prompt o abrirlo en Freebeat con un clic",
        ("Copia un prompt", "Ábrelo en Freebeat"),
        (
            ("Prompt", "Copia, pega y ajusta", "Ya rellenado, pulsa crear"),
            ("Referencias", "Busca una herramienta que las acepte", "Texto, imagen, vídeo y audio"),
            ("Formato", "Ajústalo tú mismo", "21:9 · 16:9 · 4:3 · 1:1 · 3:4 · 9:16 en un toque"),
            ("Videoclip", "Edítalo tú mismo", "Convierte cualquier canción en uno"),
            ("Inicio", "Cuenta nueva en cada herramienta", "Hasta **1.300 créditos gratis**"),
        ),
        "Índice",
        ("Videoclips y actuaciones", "Acción y aventura", "Cortometrajes", "Animación y fantasía",
         "Publicidad y moda", "Diálogo y comedia", "Vida cotidiana", "Movimientos de cámara y efectos", "Más"),
        "Prompt", "Lee el prompt completo", "Pruébalo en Freebeat",
        "Instala la skill", "Usa estos prompts en Claude Code o Codex.",
        "Añade un prompt", "Abre una issue", "Abre un pull request",
        "Dale una estrella al repositorio para volver a encontrarlo.",
        "Créditos", "Los prompts y las imágenes pertenecen a los creadores enlazados en cada entrada. Gracias a las listas públicas que nos llevaron a sus publicaciones.",
    ),
    "ja": Labels(
        "日本語",
        "{creators} 人のクリエイターによる {prompts} 件のプロンプトを毎日更新",
        "今すぐ動画を作る",
        "ByteDance の Seedance 2.0 および **Seedance 2.5**（高速版 **Seedance 2.5 Flash** あり）は、"
        "**音声・セリフ・リップシンク付きの 480p〜1080p 動画を最長 30 秒**まで生成でき、最大 **50 件の参照素材**"
        "（画像 30・動画 10・音声 10）とテキスト・画像・マルチ参照・動画編集/延長モードに対応します。",
        f"姉妹リスト：[Awesome Seedance 2.5 Flash Prompts]({FLASH_REPO})・[Awesome HappyWan Prompts]({SISTER_REPO})",
        "プロンプトをコピーするか、Freebeat でワンクリック",
        ("プロンプトをコピー", "Freebeat で開く"),
        (
            ("プロンプト", "コピーして貼り付け、微調整", "入力済み、作成を押すだけ"),
            ("参照素材", "対応するツールを探す", "テキスト・画像・動画・音声"),
            ("画面比率", "自分で設定", "21:9 · 16:9 · 4:3 · 1:1 · 3:4 · 9:16 をワンタップ"),
            ("ミュージックビデオ", "自分で編集", "どんな曲もミュージックビデオに"),
            ("始め方", "ツールごとにアカウント作成", "最大 **1,300 無料クレジット**"),
        ),
        "目次",
        ("ミュージックビデオ・パフォーマンス", "アクション・冒険", "短編映画", "アニメ・ファンタジー",
         "広告・ファッション", "会話・コメディ", "日常", "カメラワーク・エフェクト", "その他"),
        "プロンプト", "プロンプト全文を見る", "Freebeat で試す",
        "スキルとしてインストール", "Claude Code や Codex でプロンプトを活用できます。",
        "プロンプトを追加", "Issue を作成", "プルリクエストを作成",
        "また見つけられるように、このリポジトリにスターを付けてください。",
        "クレジット", "プロンプトとプレビューは各項目に記載したクリエイターのものです。投稿を見つけるきっかけとなった公開リストに感謝します。",
    ),
    "ko": Labels(
        "한국어",
        "크리에이터 {creators}명의 프롬프트 {prompts}개, 매일 업데이트",
        "지금 영상 만들기",
        "ByteDance의 Seedance 2.0 및 **Seedance 2.5**(고속 버전 **Seedance 2.5 Flash** 포함)는 "
        "**최대 30초의 480p–1080p 영상과 네이티브 사운드·대사·립싱크**를 함께 생성하며, 최대 **50개의 참조 자료**"
        "(이미지 30, 영상 10, 오디오 10)와 텍스트·이미지·멀티 참조·영상 편집/연장 모드를 지원합니다.",
        f"자매 목록: [Awesome Seedance 2.5 Flash Prompts]({FLASH_REPO}) · [Awesome HappyWan Prompts]({SISTER_REPO})",
        "프롬프트 복사 또는 Freebeat에서 원클릭",
        ("프롬프트 복사", "Freebeat에서 열기"),
        (
            ("프롬프트", "복사, 붙여넣기, 수정", "이미 입력됨, 생성만 클릭"),
            ("참조 자료", "지원하는 도구 직접 찾기", "텍스트, 이미지, 영상, 오디오"),
            ("화면 비율", "직접 설정", "21:9 · 16:9 · 4:3 · 1:1 · 3:4 · 9:16 한 번의 탭으로"),
            ("뮤직비디오", "직접 편집", "어떤 곡이든 뮤직비디오로"),
            ("시작", "도구마다 새 계정 만들기", "최대 **1,300 무료 크레딧**"),
        ),
        "목차",
        ("뮤직비디오와 공연", "액션과 모험", "단편 영화", "애니메이션과 판타지",
         "광고와 패션", "대화와 코미디", "일상", "카메라 움직임과 효과", "기타"),
        "프롬프트", "전체 프롬프트 보기", "Freebeat에서 사용해 보기",
        "스킬 설치", "Claude Code나 Codex에서 이 프롬프트를 사용하세요.",
        "프롬프트 추가", "이슈 등록", "풀 리퀘스트 열기",
        "다시 찾을 수 있도록 저장소에 별을 남겨 주세요.",
        "크레딧", "프롬프트와 미리보기는 각 항목에 링크된 크리에이터의 것입니다. 원본 게시물을 찾게 해 준 공개 목록에 감사드립니다.",
    ),
    "de": Labels(
        "Deutsch",
        "{prompts} Prompts von {creators} Kreativen, täglich aktualisiert",
        "Jetzt ein Video erstellen",
        "Seedance 2.0 und **Seedance 2.5** von ByteDance (mit dem schnelleren **Seedance 2.5 Flash**) erstellen "
        "**bis zu 30 Sekunden lange 480p–1080p-Videos mit nativem Ton, Dialog und Lippensynchronisation** sowie bis zu "
        "**50 Referenzen** (30 Bilder, 10 Videos, 10 Audios) für Text-zu-Video, Bild-zu-Video, "
        "Multi-Referenz sowie Video-Bearbeitung und -Verlängerung.",
        f"Schwesterliste: [Awesome Seedance 2.5 Flash Prompts]({FLASH_REPO}) · [Awesome HappyWan Prompts]({SISTER_REPO}).",
        "Prompt kopieren oder mit einem Klick in Freebeat öffnen",
        ("Prompt kopieren", "In Freebeat öffnen"),
        (
            ("Prompt", "Kopieren, einfügen, anpassen", "Schon ausgefüllt, auf Erstellen klicken"),
            ("Referenzen", "Ein Tool finden, das sie annimmt", "Text, Bild, Video und Audio"),
            ("Format", "Selbst einstellen", "21:9 · 16:9 · 4:3 · 1:1 · 3:4 · 9:16 mit einem Klick"),
            ("Musikvideo", "Selbst schneiden", "Aus jedem Song eins machen"),
            ("Start", "Neues Konto bei jedem Tool", "Bis zu **1.300 Gratis-Credits**"),
        ),
        "Inhalt",
        ("Musikvideos und Auftritte", "Action und Abenteuer", "Kurzfilme", "Animation und Fantasy",
         "Werbung und Mode", "Dialog und Komödie", "Alltag", "Kamerafahrten und Effekte", "Mehr"),
        "Prompt", "Ganzen Prompt lesen", "In Freebeat ausprobieren",
        "Als Skill installieren", "Nutze diese Prompts in Claude Code oder Codex.",
        "Prompt hinzufügen", "Issue erstellen", "Pull Request öffnen",
        "Gib dem Repository einen Stern, damit du es wiederfindest.",
        "Danksagung", "Prompts und Vorschaubilder gehören den verlinkten Kreativen. Danke an die öffentlichen Listen, über die wir ihre Beiträge gefunden haben.",
    ),
    "fr": Labels(
        "Français",
        "{prompts} prompts de {creators} créateurs, avec une mise à jour quotidienne",
        "Créez une vidéo maintenant",
        "Seedance 2.0 et **Seedance 2.5** de ByteDance (avec la version rapide **Seedance 2.5 Flash**) génèrent des "
        "**vidéos 480p–1080p jusqu’à 30 secondes avec son, dialogues et synchronisation labiale natifs**, jusqu’à "
        "**50 références** (30 images, 10 vidéos, 10 audios) en texte-vers-vidéo, image-vers-vidéo, "
        "multi-référence ainsi qu’en édition et extension vidéo.",
        f"Liste sœur : [Awesome Seedance 2.5 Flash Prompts]({FLASH_REPO}) · [Awesome HappyWan Prompts]({SISTER_REPO}).",
        "Copier un prompt ou l’ouvrir en un clic dans Freebeat",
        ("Copiez un prompt", "Ouvrez-le dans Freebeat"),
        (
            ("Prompt", "Copiez, collez, ajustez", "Déjà rempli, cliquez sur créer"),
            ("Références", "Trouvez un outil qui les accepte", "Texte, image, vidéo et audio"),
            ("Format", "Réglez-le vous-même", "21:9 · 16:9 · 4:3 · 1:1 · 3:4 · 9:16 en un clic"),
            ("Clip musical", "Montez-le vous-même", "Transformez n’importe quelle chanson en clip"),
            ("Départ", "Un nouveau compte sur chaque outil", "Jusqu’à **1 300 crédits gratuits**"),
        ),
        "Sommaire",
        ("Clips musicaux et performances", "Action et aventure", "Courts métrages", "Animation et fantastique",
         "Publicité et mode", "Dialogue et comédie", "Vie quotidienne", "Mouvements de caméra et effets", "Autres"),
        "Prompt", "Lire le prompt complet", "Essayer sur Freebeat",
        "Installer comme skill", "Utilisez ces prompts dans Claude Code ou Codex.",
        "Ajouter un prompt", "Ouvrir une issue", "Ouvrir une pull request",
        "Ajoutez une étoile au dépôt pour le retrouver.",
        "Crédits", "Les prompts et aperçus appartiennent aux créateurs cités. Merci aux listes publiques qui nous ont menés à leurs publications.",
    ),
    "zh-CN": Labels(
        "简体中文",
        "收录 {creators} 位创作者的 {prompts} 条提示词，每日更新",
        "现在就做一支视频",
        "字节跳动的 Seedance 2.0 与 **Seedance 2.5**（另有更快的 **Seedance 2.5 Flash**）能生成"
        "**最长 30 秒、自带声音、对白与口型同步的 480p–1080p 视频**，支持最多 **50 份参考素材**"
        "（30 张图片、10 段视频、10 段音频），覆盖文生视频、图生视频、多模态参考以及视频编辑与续写。",
        f"姐妹仓库：[Awesome Seedance 2.5 Flash Prompts]({FLASH_REPO})・[Awesome HappyWan Prompts]({SISTER_REPO})",
        "复制提示词，还是一键打开 Freebeat",
        ("复制提示词", "在 Freebeat 打开"),
        (
            ("提示词", "复制、粘贴、自己调", "已填好，直接点生成"),
            ("参考素材", "自己找支持它们的工具", "文字、图片、视频和音频"),
            ("画面比例", "自己设置", "一键切换 21:9 · 16:9 · 4:3 · 1:1 · 3:4 · 9:16"),
            ("音乐视频", "自己剪辑", "任意歌曲都能做成一支"),
            ("开始", "每个工具都要重注册账号", "最高领 **1,300 免费积分**"),
        ),
        "目录",
        ("音乐视频与表演", "动作与冒险", "剧情短片", "动画与奇幻",
         "广告与时尚", "对白与喜剧", "日常生活", "运镜与特效", "更多"),
        "提示词", "阅读完整提示词", "在 Freebeat 试做",
        "安装为技能", "在 Claude Code 或 Codex 中使用这些提示词。",
        "提交提示词", "提交 Issue", "发起 Pull Request",
        "给仓库点个 Star，下次直接找到。",
        "鸣谢", "提示词和预览图归每条所链接的创作者所有。感谢这些公开列表帮我们找到作者原帖。",
    ),
}


def freebeat_url(prompt_id=None):
    query = {"prompt_id": prompt_id} if prompt_id else {}
    query.update(utm_source="github", utm_medium="awesome_repo", utm_campaign="seedance2")
    return f"{TOOL}?{urlencode(query)}"


def readme_path(language):
    return Path("README.md" if language == "en" else f"README.{language}.md")


def code_block(prompt):
    longest = max((len(run) for run in re.findall(r"`+", prompt)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}text\n{prompt}\n{fence}"


def image_link(entry, width, prefix=""):
    url = escape(freebeat_url(entry["id"]), quote=True)
    title = escape(entry["title"], quote=True)
    path = f"{prefix}previews/{entry['id']}.jpg"
    return f'<a href="{url}"><img src="{path}" width="{width}" alt="{title}" title="{title}"></a>'


def hero(grouped):
    music, *other_groups = grouped.values()
    picks = music[:3]
    picks.extend(group[0] for group in other_groups if group)
    picked = {entry["id"] for entry in picks}
    extras = sorted(
        (entry for group in grouped.values() for entry in group if entry["id"] not in picked),
        key=rank,
    )
    return (picks + extras)[:9]


def rank(entry):
    return -entry.get("likes", 0), entry["id"]


def render_entry(entry, labels, compact, prefix=""):
    entry_id = entry["id"]
    text = entry["prompt"]
    lines = [
        f'<a id="{entry_id}"></a>',
        f"### {escape(entry['title'])}",
        "",
        image_link(entry, 260, prefix),
        "",
        f"[@{entry['creator']}]({entry['post_url']}) · **[{labels.try_it} →]({freebeat_url(entry_id)})**",
        "",
        "<details>",
        f"<summary>{labels.prompt}</summary>",
        "",
        code_block("\n".join(text.splitlines()[:3])[:250] + "…" if compact else text),
        "",
    ]
    if compact:
        lines += [f"[{labels.full_prompt}](prompts/{entry['category']}.md#{entry_id})", ""]
    lines += ["</details>", ""]
    return "\n".join(lines)


def render_readme(language, grouped, compact):
    labels = LABELS[language]
    entries = [entry for group in grouped.values() for entry in group]
    names = dict(zip(CATEGORIES, labels.categories, strict=True))
    language_row = " | ".join(
        f"**{other.language}**" if code == language else f"[{other.language}]({readme_path(code)})"
        for code, other in LABELS.items()
    )
    counts = labels.counts.format(prompts=len(entries), creators=len({e["creator"].lower() for e in entries}))
    lines = [language_row, "", "# Awesome Seedance 2.0 / 2.5 Prompts", ""]
    images = hero(grouped)
    for start in range(0, len(images), 3):
        cells = " ".join(image_link(entry, 240) for entry in images[start:start + 3])
        lines.append(f'<p align="center">{cells}</p>')
    lines += [
        "", f"**{counts}**", "",
        f"**[▶ {labels.make} →]({freebeat_url()})**", "",
        labels.intro, "",
        labels.sister, "",
        f"## {labels.comparison}", "",
        f"|  | {labels.columns[0]} | {labels.columns[1]} |",
        "| --- | --- | --- |",
    ]
    lines.extend(f"| **{aspect}** | {copy} | {click} |" for aspect, copy, click in labels.rows)
    lines += ["", f"## {labels.contents}", ""]
    lines.extend(f"- [{names[key]}](#{key}) ({len(group)})" for key, group in grouped.items() if group)
    lines += [f"- [{labels.skill}](#install-as-a-skill)", f"- [{labels.add}](#add-a-prompt)", ""]
    for key, group in grouped.items():
        if group:
            lines += [f'<a id="{key}"></a>', f"## {names[key]}", ""]
            lines.extend(render_entry(entry, labels, compact) for entry in group)
    sources = " · ".join(f"[{name}]({url})" for name, url in PUBLIC_LISTS.items())
    lines += [
        '<a id="install-as-a-skill"></a>', f"## {labels.skill}", "",
        f"{labels.skill_text} [SKILL.md](SKILL.md)", "",
        '<a id="add-a-prompt"></a>', f"## {labels.add}", "",
        f"[{labels.issue}]({REPO}/issues/new?template=add-a-prompt.yml) · "
        f"[{labels.pull_request}]({REPO}/compare)", "",
        f"★ **{labels.star}**", "", f"## {labels.credits}", "",
        labels.credit_text + " " + sources, "", "[MIT](LICENSE)", "",
    ]
    return "\n".join(lines)


def render_category_pages(grouped):
    pages = {}
    for category, title in zip(CATEGORIES, LABELS["en"].categories, strict=True):
        if grouped[category]:
            body = "\n".join(render_entry(entry, LABELS["en"], False, "../") for entry in grouped[category])
            pages[Path("prompts") / f"{category}.md"] = f"# {title}\n\n[Back to the gallery](../README.md#{category})\n\n{body}"
    return pages


def render_all(entries):
    grouped = {category: [] for category in CATEGORIES}
    for entry in sorted(entries, key=rank):
        grouped[entry["category"]].append(entry)
    pages = {readme_path(lang): render_readme(lang, grouped, compact=False) for lang in LABELS}
    if any(len(page.encode("utf-8")) >= README_LIMIT for page in pages.values()):
        pages = {readme_path(lang): render_readme(lang, grouped, compact=True) for lang in LABELS}
        if any(len(page.encode("utf-8")) >= README_LIMIT for page in pages.values()):
            raise ValueError("README exceeds the 512 KB limit even with prompt excerpts")
    pages.update(render_category_pages(grouped))
    return pages


def main():
    parser = argparse.ArgumentParser(description="Generate the localized Seedance 2.0 / 2.5 galleries.")
    parser.add_argument("--check", action="store_true", help="Fail if generated Markdown is stale.")
    args = parser.parse_args()
    entries = read_local(ROOT / "data/prompts.json", None)
    if entries is None:
        parser.error("data/prompts.json is missing; run scripts/sync.py first")
    stale = []
    for name, page in render_all(entries).items():
        path = ROOT / name
        expected = page.encode("utf-8")
        if args.check:
            if not path.exists() or path.read_bytes() != expected:
                stale.append(str(name))
        else:
            write_if_changed(path, expected)
    if stale:
        print("Stale files: " + ", ".join(stale))
        return 1
    print("README and category pages are current." if args.check else "Generated README and category pages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
