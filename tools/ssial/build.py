#!/usr/bin/env python3
"""Build the two 1977 Ssi'al-ui Sori source pages for beopjeonghak."""
import html, pathlib

SITE = pathlib.Path.home() / "workspaces/beopjeonghak"
BASE = "https://beopjeonghak.vercel.app/"

HEAD = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <meta name="color-scheme" content="light" />
  <title>{title} — Beopjeonghak</title>
  <meta name="description" content="{desc}" />
  <meta property="og:title" content="{title} — Beopjeonghak" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{base}{slug}.html" />
  <meta property="og:image" content="{base}images/{img0}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{title} — Beopjeonghak" />
  <meta name="twitter:description" content="{desc}" />
  <meta name="twitter:image" content="{base}images/{img0}" />
  <link rel="icon" href="favicon.svg" type="image/svg+xml" />
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" />
  <link rel="stylesheet" href="styles.css" />
</head>
<body id="top" class="page-source-doc">
  <a class="skip-link" href="#main">Skip to content</a>

  <header class="site-header">
    <div class="wrap masthead">
      <p class="site-title">
        <a href="index.html">Beopjeonghak <span class="ko" lang="ko">법정학</span></a>
      </p>
      <nav class="site-nav" aria-label="Primary">
        <ul>
          <li><a href="collections.html"><span class="nav-num">01</span>Collections</a></li>
          <li><a href="daily.html"><span class="nav-num">02</span>Daily Phrases</a></li>
          <li><a href="biography.html"><span class="nav-num">03</span>Biography</a></li>
          <li><a href="news.html"><span class="nav-num">04</span>News Updates</a></li>
          <li><a href="research.html" aria-current="page"><span class="nav-num">05</span>Research</a></li>
          <li><a href="sources.html"><span class="nav-num">06</span>Sources</a></li>
        </ul>
      </nav>
    </div>
  </header>

  <main id="main" class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="research.html#archives">← Back to Research &amp; Primary Sources</a>
      <span class="crumb-sep" aria-hidden="true">·</span>
      <a href="index.html">Beopjeonghak</a>
    </nav>

    <section class="research-head" aria-labelledby="doc-title">
      <div class="research-head-grid">
        <div class="research-title-col">
          <h1 id="doc-title">{h1}</h1>
          <p class="research-scope">{scope}</p>
        </div>

        <nav class="section-index" aria-label="Document sections">
          <p class="section-index-label">Contents</p>
          <ol>
            <li><a href="#scan"><span class="nav-num">01</span>Page Scans</a></li>
            <li><a href="#translation"><span class="nav-num">02</span>English Translation</a></li>
            <li><a href="#original"><span class="nav-num">03</span>Original Text</a></li>
            <li><a href="#notes"><span class="nav-num">04</span>Textual Notes</a></li>
          </ol>
        </nav>
      </div>
    </section>
"""

SCAN = """
    <section id="scan" class="chapter" aria-labelledby="heading-scan">
      <div class="chapter-head">
        <div class="chapter-title-group">
          <span class="chapter-num">01</span>
          <h2 id="heading-scan">Page Scans</h2>
          <span class="chapter-ko" lang="ko">{scan_ko}</span>
        </div>
        <span class="chapter-note"><a href="{issue_url}">Issue page and full PDF on ssialsori.org →</a></span>
      </div>
      <div class="scan-pages">
{figs}
      </div>
    </section>
"""

SECTION = """
    <section id="{id}" class="chapter" aria-labelledby="heading-{id}">
      <div class="chapter-head">
        <div class="chapter-title-group">
          <span class="chapter-num">{num}</span>
          <h2 id="heading-{id}">{h2}</h2>
          <span class="chapter-ko" lang="ko">{ko}</span>
        </div>
        <span class="chapter-note">{note}</span>
      </div>
      <div class="doc-prose{cls}"{lang}>
{body}
      </div>
    </section>
"""

NOTES = """
    <section id="notes" class="sources-band" aria-labelledby="heading-notes">
      <div class="chapter-head">
        <div class="chapter-title-group">
          <span class="chapter-num">04</span>
          <h2 id="heading-notes">Textual Notes</h2>
          <span class="chapter-ko" lang="ko">해제와 주석</span>
        </div>
      </div>
      <div class="gaps-grid">
{items}
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap footer-compact">
      <p><strong>Primary Source Edition.</strong> Compiled for <a href="index.html">Beopjeonghak</a> by Matty Wegehaupt (<span lang="ko">오상진</span>). Return to <a href="research.html#archives">Research &amp; Primary Sources</a>.</p>
    </div>
  </footer>
</body>
</html>
"""


def paras(blocks, indent="        "):
    """blocks: list of str (paragraph HTML) or ('break',) / ('quote', html) / ('box', [p,...])."""
    out = []
    for b in blocks:
        if isinstance(b, tuple):
            kind = b[0]
            if kind == "break":
                out.append(f'{indent}<p class="doc-break" aria-hidden="true">{b[1]}</p>')
            elif kind == "quote":
                out.append(f'{indent}<blockquote class="doc-quote"><p>{b[1]}</p></blockquote>')
            elif kind == "box":
                inner = "".join(f"<p>{p}</p>" for p in b[1])
                out.append(f'{indent}<div class="doc-box">{inner}</div>')
            elif kind == "h":
                out.append(f'{indent}<p><strong>{b[1]}</strong></p>')
        else:
            out.append(f"{indent}<p>{b}</p>")
    return "\n\n".join(out)


def build(d):
    figs = "\n".join(
        f'        <figure><img src="images/{img}" alt="{html.escape(d["alt"])}, page {pg}" width="856" height="1168" loading="{"eager" if i < 2 else "lazy"}" decoding="async" /><figcaption>p. {pg}</figcaption></figure>'
        for i, (img, pg) in enumerate(d["imgs"])
    )
    page = HEAD.format(base=BASE, img0=d["imgs"][0][0], **{k: d[k] for k in ("title", "desc", "slug", "h1", "scope")})
    page += SCAN.format(scan_ko=d["scan_ko"], issue_url=d["issue_url"], figs=figs)
    page += SECTION.format(id="translation", num="02", h2="English Translation", ko="영문 번역",
                           note=d["tr_note"], cls="", lang="", body=paras(d["en"]))
    page += SECTION.format(id="original", num="03", h2="Original Text", ko="원문",
                           note=d["ko_note"], cls=" doc-prose-ko", lang=' lang="ko"', body=paras(d["ko"]))
    items = "\n\n".join(
        f'        <div class="gap-item">\n          <h3>{h}</h3>\n          <p>{p}</p>\n        </div>' for h, p in d["notes"]
    )
    page += NOTES.format(items=items)
    (SITE / f'{d["slug"]}.html').write_text(page)
    print("wrote", d["slug"])


# ---------------------------------------------------------------- July 1977
JUL = dict(
    slug="mowol-moil-1977",
    title="A Certain Month, A Certain Day (1977)",
    desc="Page scans, transcribed Korean text, and full English translation of Beopjeong's essay 某月某日, Ssi'al-ui Sori no. 65 (July 1977), pp. 42–45.",
    h1='“A Certain Month, A Certain Day” <span class="ko" lang="ko">某月某日</span>',
    scope='Beopjeong (<span lang="ko">법정</span>), byline “Seunim, Bulil-am, Songgwang-sa” (<span lang="ko">松廣寺 佛日庵 스님</span>). <em>Ssi’al-ui Sori</em> (<span lang="ko">씨알의 소리</span>) no. 65, July 1977, pp. 42–45, in the column section (<span lang="ko">칼럼</span>).',
    scan_ko="씨알의 소리 제65호 (1977년 7월), 42–45쪽",
    issue_url="https://www.ssialsori.org/45/?bmode=view&amp;idx=20419630",
    alt="Ssi'al-ui Sori no. 65 (July 1977), Beopjeong, 某月某日",
    imgs=[(f"ssial-1977-07-p{p}.jpg", p) for p in range(42, 46)],
    tr_note="Translated from the July 1977 print",
    ko_note="Transcribed from the July 1977 print; spelling as printed",
    en=[
        "After a few rounds of rain, weeds have grown thick all over the temple grounds (<em>doryang</em>). Seen for what they are, the plants themselves could never be weeds. But to anyone who does not know what they are for, or has no use for them, they can only be a nuisance. I kept putting it off, and a few days ago I finally took up a hoe and started weeding. It is work I have to get done sooner or later. Working alone, I can weed all day and the patch does not shrink. By the time I am halfway through, new weeds are coming up where I started. They say defilements are endless (<em>beonnoe mujin</em>, <span lang=\"zh-Hant\">煩惱無盡</span>); perhaps weeds are endless too. Even so, I will keep weeding all summer, with the will of someone clearing the field of the mind (<em>simjeon</em>, <span lang=\"zh-Hant\">心田</span>).",
        "I think I can guess where farmers’ endless patience comes from. If it is like this with a hillside plot the size of my palm, how hard must it be for those who work the open fields, burning under the summer sun? Farmers learn and grow endless patience through the soil, and they take the virtue the soil holds into their own bodies. You cannot deceive the soil, and the soil does not deceive us. It lets us reap as much as we sowed and tended.",
        "City people are mostly hasty and short of patience. Living in a race against the clock has something to do with it, but might the cause be a basic lack of endurance that comes from living far from the soil? The soil has a cosmic order. Waiting on it is never wasted. In the soil there is none of the betrayal of the human city, where you wait and wait for your turn and are then refused the ride. At least in the soil there is none of the corruption over the supply of farm chemicals that crooked officials commit now and then.",
        "In the woods behind the hermitage a cuckoo is calling itself hoarse. Wild roses bloom in clumps along the foot of the mountain. I hope for a good harvest again this year: not a harvest that looks fine in the statistics, but a real one, which farmers who sowed and tended with their sweat can gather in with joy.",
        ("break", "× × ×"),
        "A storm all day today, from morning on. When a storm hits the mountains, my hermitage becomes a remote island in an endless sea. The swaying trees roar like angry waves. Up this high, the rain driving against the window sounds like thrown sand. On nights like this deep sleep does not come. The birds and animals in the woods probably cannot sleep either, with the branches shaking and their nests cold and bleak. Living in the mountains, you come to feel one with the forest.",
        "I had a hard day today. I had to run out into the storm and cover the woodpile with a rain cover. I would climb the ladder and tie down one side, and the other side would flap up; I would tie down that side, and the first would flap and fly off. After nearly an hour of wrestling with it, I finally got it covered during a short lull in the wind.",
        ("break", "· · · · · · · · · · · ·"),
        "I read <cite>The Way of Man According to the Teaching of Hasidism</cite>, compiled by Martin Buber. It is a pocket edition of barely fifty pages, but its content is immense. This must be what people mean by a good book. It gives deep thought in few words, and it gives meaning to our living each day. A book like this was not written out of knowledge; it must be a record taken down from some inspiration.",
        "A rabbi of northern White Russia is unjustly imprisoned in Petersburg, as if the righteous were bound to suffer in every time and place. Seeing his grave and serene face, the chief jailer takes a liking to him. One day the chief jailer asks the rabbi:",
        ("quote", "“It is said that almighty God asked Adam, ‘Where are you?’ How should we understand this?”<br />“God asks every person, ‘Where are you in your world? So many of the years and days given to you have passed; how far along have you come?’ So what God says is something like this: ‘You have now lived forty-six years. How far along are you?’”"),
        "So the rabbi said.",
        "When the chief jailer heard his own age, he came to himself with a start, laid his hand on the rabbi’s shoulder, and cried, “Yes, that’s so!” But his heart was trembling.",
        "The chief jailer had probably asked about Adam’s sin, but the rabbi’s answer meant: “You are Adam. The one God asks ‘Where are you?’ is you yourself.” Asked about the branch, he answered with the root. An answer like this is the teaching of a righteous person, the kind that brings light to an age. A true teaching is not a simple answer. It makes the one who asks open his eyes with a start. It brings about an essential opening of the eye (<em>gaean</em>, <span lang=\"zh-Hant\">開眼</span>).",
        "So let us ask too. Where am I in my world? So many of the years and days given to me have passed; how far along have I come in my world? Where are we in our world? Our government? Our country? How far along, truly, has our people come?",
        "The teaching of Hasidism also says:",
        ("quote", "“Every person is a new being in the world, called to fulfill his own particularity in the world. Truly, failing to do this is the very reason the coming of the Messiah is delayed.”"),
        "Buber explains it this way. Everyone can come to God, but each person comes by a different way. Humanity’s greatest hope lies in these differences between people, in the fact that their abilities and inclinations differ. How much respect this shows for individual creativity and endless variety!",
        "For us today, philistines (<em>sokmul</em>, <span lang=\"zh-Hant\">俗物</span>) who only try to resemble one another in uniformity, are these not words to engrave deep within us? One enlightened sage cries out, “A God who could be received in only one way: what kind of God would that be?”",
        "And yet in the end the teaching of Hasidism tells us to forget ourselves, that is, to get free of self-attachment (<em>ajip</em>, <span lang=\"zh-Hant\">我執</span>). It says to begin with yourself, not to end with yourself. Make yourself the starting point, but not the goal. Know yourself, but do not be captured by yourself.",
        ("quote", "“Do not keep brooding over what you did wrong. Pour the strength of spirit you now waste on reproaching yourself into an active relationship with the world, as your calling is. Where you must turn your attention is not yourself but the world.”"),
        "After hearing good words, my blood seems to run clear and my breath comes easier. How much are we blinded and deafened in daily life by useless things and noises? The night is deep. A cuckoo (<em>dugyeonsae</em>) is crying as if it were coughing blood. Is it crying out, “How can you sleep in peace, blind and deaf?” I want to thank Father Jang Ik (<span lang=\"ko\">張益</span>), who translated these Hasidic teachings, and the library of the Seoul Province of the Society of St. Paul, which sent this book so I could read it in the mountains.",
        ("quote", "“God dwells wherever human beings let him in.”"),
    ],
    ko=[
        "몇차례 비가 내리고 나더니 온 도량(道場)에 잡초가 무성하게 자라고 있다. 물론 풀 그 자체를 봐서는 결코 잡초일 수 없겠지만, 그 존재의미를 모르거나 그것을 필요로 하지 않는 쪽에서 보면 귀찮은 잡초일 수밖에 없다. 미적미적 미루어 오다가 며칠 전부터 호미를 들고 김을 매기로 했다. 언제하여도 내가 해치워야 할 일이니까. 호락질이라 종일을 매도 줄지 않는다. 반쯤 매고 나면, 처음 맨 곳에서 다시 새 풀이 돋아오른다. 번뇌무진(煩惱無盡)이라더니 잡초도 무진인가. 그렇다 하더라도 여름내 나는 이런 김매기를 계속할 것이다. 심전(心田)을 개간하는 의지력을 가지고.",
        "농부들의 끝없는 인내력의 그 원천을 짐작할 것같다. 손바닥만한 산전(山田)을 가지고도 이러는데, 들녘에서 뙤약볕에 타면서 하는 일손들은 얼마나 고될 것인가. 농부들은 흙을 통해서 끝없는 인내력을 배우고 기른다. 그리고 그 흙이 지닌 덕(德)을 몸소 익히고 있다. 흙은 속일 수가 없다. 흙도 또한 우리를 속이지 않는다. 뿌리고 가꾼 것만큼 거두게 하니까.",
        "도시에서 사는 사람들이 대개가 성급하고 참을성이 모자라는 것은 시간을 다투는 생활환경에도 이유야 없지 않겠지만, 흙을 멀리한 데서 온 원초적인 인내력의 결핍에 그 원인이 있지 않을까. 흙에는 우주적인 질서가 있다. 기다려도 헛되지 않는 보람이 있다. 인간의 도시에서처럼 애써 기다린 끝에 겨우 차례가 되었는데도 승차를 거부당하는 그런 배신(背信)이 흙에서는 없다. 못된 공무원들이 이따금 저지르고 있는 농약의 수급에 대한 비리(非理)가 적어도 흙에서만은 없다.",
        "뒷 숲에서 뻐꾸기가 자지러지게 울고 있다. 산자락에는 들찔레가 무더기로 피어 오른다. 올해도 풍년이 들었으면 좋겠다. 통계 숫자상의 허울좋은 풍년이 아니라, 땀흘려 뿌리고 가꾼 농민들이 기쁘게 거두어들일 진짜 풍년이 왔으면 좋겠다.",
        ("break", "× × ×"),
        "오늘은 아침부터 종일 폭풍우. 산속에 폭풍우가 불어 닥치면 내 암자(庵子)는 망망대해에 둘러싸인 외진 섬이 된다. 쏠리는 수목(樹木)들이 성난 파도처럼 요란스럽다. 높은 곳이라 창문에 들이치는 비바람이 모래를 흩뿌리는 것같다. 이런 날 밤에는 깊은 잠이 오질 않는다. 숲속의 새나 짐승들도 아마 잠을 못 이룰 것이다. 가지가 흔들리고 둥지가 스산할 테니까. 산에 살면 숲과 일체감을 갖게 된다.",
        "오늘 하루 고생을 많이 했다. 비바람 속에 뛰어들어 나무벼늘에 우장을 덮어야 했다. 사닥다리를 올라가 한 쪽을 묶어놓으면 다른 쪽이 펄럭거리며 들고 일어나고, 다른 쪽을 묶어놓으면 또 한 쪽이 펄럭거리며 날아가곤 했다. 한시간 가까이 실랑이를 치다가 바람이 조금 뜸한 사이에 겨우 덮어놓을 수 있었다.",
        ("break", "· · · · · · · · · · · ·"),
        "마르틴 부버가 엮은 「하씨딤의 가르침에 따른 인간의 길」을 읽었다. 문고판으로 50페이지 밖에 안된 부피이지만 그 내용은 실로 거대하다. 좋은 책이란 이런 책을 두고 한 말일 것이다. 간결한 표현을 가지고 깊은 사색을 안겨주니까, 그리고 우리에게 하루하루를 살고 있는 의미를 부여하는 내용이니까. 이런 책은 지식에 의해 쓰여진 것이 아니라 어떤 영감에 의해 받아 써진 기록일 것이다.",
        "북부 백러시아의 한 랍비가 페티스부르그에서 부당하게 투옥된다. 언제 어디서나 의인들은 수난을 겪게 마련인듯이. 그의 근엄하고 평온한 얼굴을 보고 간수장도 호감을 갖는다. 어느날 간수장이 랍비에게 묻는다.",
        ("quote", "“전능하신 하느님이 아담에게 ‘너 어디 있느냐’고 하셨다는데, 이 말을 우리가 어떻게 이해해야 할까요?”<br />“하느님은 사람 하나하나에게 ‘너는 너 세상 어디에 있느냐? 네게 주어진 몇몇 해가 지나고 몇몇 날이 지났는데 그래, 너는 네 사람 어디쯤까지 와 있느냐’고 물으십니다. 그러니까 하느님이 하시는 말씀은 ‘너는 이제 마흔 여섯 살을 살았는데 그래 어디쯤 와 있느냐’ 하는 식이지요”"),
        "라고 랍비는 말했다.",
        "간수장은 자기 나이를 듣자 정신이 번쩍 들어 랍비의 어깨에 손을 얹고 “암 그렇죠”하고 외쳤으나 마음은 떨렸다.",
        "간수장이 물은 것은 아담의 죄에 대해서였겠지만, 랍비의 대답은 “네가 바로 아담이다” “너 어디 있느냐”고 하느님이 물으시는 사람은 바로 네 자신이란 말이라는 뜻. 가지를 물은 것을 뿌리로써 대답한 것이다. 이런 답이야말로 그 시대를 빛나게 하는 의인의 가르침이다. 바른 가르침은 단순한 대답이 아니라, 묻는 이로 하여금 번쩍 눈을 뜨게 한다. 본질적인 개안(開眼)을 시켜주는 것이다.",
        "그렇다. 우리도 한번 물어보자. 나는 내 세상 어디에 와 있을까? 내게 주어진 몇몇 해가 지나고 몇몇 날이 지났는데, 나는 내 세상 어디쯤까지 와 있을까? 우리는 우리 세상 어디쯤에 와 있을까? 우리 정부는? 우리 나라는? 우리 겨레는 과연 어디쯤까지 와 있을까?",
        "하씨딤의 가르침은 또 이렇게 말한다.",
        ("quote", "“사람은 하나하나 세상에서 새로운 존재이고, 세상에서 자기의 특성을 실현하도록 소명을 받고 있다. 참으로 이같이 행하지 않는 것이 바로 베시아의 왕림이 늦어지고 있는 까닭이다.”"),
        "부버는 이를 다음과 같이 풀이하고 있다. 모든 사람이 다 하느님께 나아갈 수 있으나 저마다 나아가는 길은 다르다. 인류의 가장 큰 희망은 인간사이의 이런 상이점(相異點)에 있다. 능력과 성향이 서로 다른 점에 있다는 것이다. 개인의 창의력과 무한한 다양성을 얼마나 존중하고 있는 말인가?",
        "그저 획일적으로 닮아가려고만 하는 속물(俗物)스런 오늘의 우리들로서는 간여라도 깊이깊이 새겨둘 말씀이 아닌가. “한가지로밖에 받을 줄 모르는 하느님이라면 그게 무슨 하느님이겠느냐”고 한 달관자는 외치고 있다.",
        "그러면서도 하씨딤의 가르침은 마침내는 자기를 잊어버리라고 한다. 즉 아집(我執)에서 벗어나라는 것이다. 자기로부터 시작하라고 했지 자기에게서 그치라고 하지는 않았다. 자기를 출발점으로 삼되 목표삼지는 말라는 것. 자기를 파악하되 자기에게 사로잡혀서는 안 된다는 가르침이다.",
        ("quote", "“네가 잘못한 것에 대해서 계속 근심하지 말고, 지금 자책하느라 낭비하고 있는 정신력을 오히려 본연의 소명대로 세상과의 적극적인 관계에 쏟으라. 네가 관심을 기울여야 할 곳은 너 자신이 아니라 세상이다”"),
        "좋은 말씀을 듣고 나면 피가 맑아지고 숨결이 한결 트이는 것같다. 우리들의 일상(日常)은 무익한 사물과 소리에 얼마나 많이 눈멀고 귀먹고 있는가. 밤이 깊었다. 두견새가 피맺힌 소리로 울고 있다. 눈멀고 귀먹은 채 어찌 편히 잠들까보냐고 외치는 소리인가. 하씨딤의 가르침을 옮겨 주신 張 益 신부님과 이런 책을 산에서 읽도록 보내준 성바오로수도회 서울관구 도서관에 감사를 드리고 싶다.",
        ("quote", "“하느님은 인간이 받아들이는 곳이면 어디서나 머무십니다”"),
    ],
    notes=[
        ("Not in Yeo Taedong’s 2021 inventory",
         "Yeo Taedong’s 2021 study of Beopjeong’s 1970s writing states that Beopjeong published nothing in <em>Ssi’al-ui Sori</em> in 1977 (<span lang=\"ko\">1977년에 접어들어 법정은 &lt;씨알의 소리&gt;에 글을 싣지 않는다</span>, <em>Journal of Buddhism and Society</em> 13:1, p. 74). This issue’s table of contents lists <span lang=\"ko\">某月某日 … 法頂 · 42</span>, and the essay carries his byline."),
        ("Martin Buber, <cite>The Way of Man</cite>",
         "The book is Martin Buber’s <cite>The Way of Man According to the Teaching of Hasidism</cite> (1948), in Father Jang Ik’s Korean translation. Buber identifies the imprisoned rabbi as Shneur Zalman of Liadi. The English above translates Beopjeong’s Korean wording, not Buber’s English text. Beopjeong was forty-six by Korean count in 1977, the same age the rabbi names to the jailer; the essay does not remark on it."),
        ("Marks in the print",
         "Two breaks are printed in the essay: a row of three crosses (× × ×) after the farming passage, and three full rows of dots on p. 43 after the storm passage. The issue does not explain the rows of dots. Both are reproduced here as breaks."),
        ("Readings and misprints",
         "Kept as printed: <span lang=\"ko\">페티스부르그</span> (Petersburg); <span lang=\"ko\">네 사람 어디쯤까지</span>, where the sense requires “your world” or “your life”; <span lang=\"ko\">베시아</span>, a misprint for <span lang=\"ko\">메시아</span> (Messiah); and <span lang=\"ko\">간여라도</span>, whose meaning is unclear and is translated by the sense of the sentence. <span lang=\"ko\">둥지</span> (nest) is partly blurred in the scan."),
    ],
)

# ---------------------------------------------------------------- Nov–Dec 1977
HANSHAN_ZH = "白鶴銜苦桃<br />千里作一息<br />欲往蓬萊山<br />將此充糧食<br />未達毛摧落<br />離群心慘惻<br />欲歸舊來巢<br />妻子不相識<br />(寒山)"
HANSHAN_KO = "흰 두룸 쓴 복숭 입에 물고<br />천리 날다가 한 숨 태우며<br />봉래산 가자는 그 길에 이것으로 배를 채우련다.<br />가기 전 털 다 떨어져 없어 무리에 못끼이고 맘만 슬퍼<br />도리켜 옛 둥지 찾아드니<br />아내 자식 알아도 못보는구나"

DEC = dict(
    slug="looking-back-1977",
    title="Looking Back on 1977",
    desc="Page scans, transcribed Korean text, and full English translation of Beopjeong's 1977년을 돌아보며, Ssi'al-ui Sori no. 69 (November–December 1977), pp. 23–28.",
    h1='“Looking Back on 1977” <span class="ko" lang="ko">1977년을 돌아보며</span>',
    scope='Beopjeong (<span lang="ko">法頂</span>), byline “Seunim, Bulil-am, Songgwang-sa” (<span lang="ko">스님 · 松廣寺 佛日庵</span>). <em>Ssi’al-ui Sori</em> (<span lang="ko">씨알의 소리</span>) no. 69, November–December 1977, pp. 23–28, in the special section “Looking Back on ’77” (<span lang="ko">特輯 〈’77年을 돌아보며〉</span>) with Han Wansang, Ko Un and In Myung-jin.',
    scan_ko="씨알의 소리 제69호 (1977년 11·12월 합본호), 23–28쪽",
    issue_url="https://www.ssialsori.org/45/?bmode=view&amp;idx=20419689",
    alt="Ssi'al-ui Sori no. 69 (Nov–Dec 1977), Beopjeong, 1977년을 돌아보며",
    imgs=[(f"ssial-1977-11-p{p}.jpg", p) for p in range(23, 29)],
    tr_note="Translated from the November–December 1977 print",
    ko_note="Transcribed from the 1977 print; spelling as printed",
    en=[
        ("h", "1"),
        "Human life looks like a repetition of much the same things. But because life in this body, our present existence, happens only once, it is absolute. When so precious a life is bright and upright, it shines and lights up even the neighbors around it. But if lives are dark and diseased, the society they live in cannot help being bleak too.",
        "Some will surely challenge me: why do you see this fine world only as dark and diseased? But what we saw, heard and ran into day after day last year was more hopeless and suffocating than in any year before.",
        "If we did not have the garden of forgetting called absent-mindedness, I think most of us would have become mental patients. No, perhaps all of us in this land today are suffering from mental illness, because the air of this region is one in which the irrational, not common sense, and the abnormal, not the normal, surround us. The state of mind of the writer of these lines is bleak beyond words.",
        ("h", "2"),
        "In 1977, too, the sun rises and the days end as always……",
        "For a while the words “sign of repentance” (<em>gaejeon-ui jeong</em>, <span lang=\"zh-Hant\">改悛의 情</span>) and “leniency” (<em>gwanyong</em>, <span lang=\"zh-Hant\">寬容</span>) went back and forth in political circles. The idea was that if the people under arrest showed a sign of repentance, those in power might grant leniency. At the time I felt no small confusion about language. I know that the meanings of words today have turned strangely from what they once were, but I could not help being bewildered by language that contradicted itself.",
        "Leniency means the generous magnanimity the strong show the weak. Generous magnanimity comes without conditions. To give without condition, or to receive generously, is the true meaning of leniency. To set out conditions before giving anything is not leniency. That is how people who wield power usually express themselves, East and West, past and present. But if you show leniency, then show it. What does “might grant” mean? Leniency is the opposite of stinginess, yet they show stinginess even where they ought to be boundlessly generous.",
        "It comes down to the side holding the sword’s hilt showing no magnanimity and asking the people standing at the sword’s point to be magnanimous. If there is a sign of repentance to be shown in return for being received generously, would the proper order not be to show leniency first?",
        "I remember it as a matter of deep regret that those in power, to the end, grudgingly withheld leniency from the “senseless few” (<em>moljigak</em>, <span lang=\"zh-Hant\">沒知覺</span>).",
        "Since long ago leniency has been held to be a virtue that a ruler must have. Leaving other countries’ histories aside, from the kings of Goguryeo, Baekje and Silla through Goryeo and Joseon, there were some vicious tyrants and foolish rulers, but for the most part benevolent rulers governed this people. They did not rule by coercive force; they governed benevolently through the virtue of leniency. That is why the common people (<em>minjung</em>) were convinced that the affairs of the nation were their own affairs, and why they could overcome each national crisis, however hard. In the face of generous leniency, no one can abandon loyalty. Our reality today is that we badly, badly need leniency from those who govern.",
        ("h", "3"),
        "One of the things that fills the foreground of our memory of 1977 is the noise over the withdrawal of U.S. ground troops and the lobbying of the U.S. Congress. Everyone in this country has heard this bitter story until their ears are calloused, is hearing it now, and will have to keep hearing it. Our illusion, drilled into us, that this country would collapse overnight without America is slowly wearing off, and in that respect I think it is rather a good thing. Whatever the reasons for the withdrawal of U.S. ground troops, is it not time for an independent people with five thousand years of history to break away from dependence on outsiders and stand on its own strength? On whom must we go on fawning and leaning?",
        "In international society there are no permanent enemies, and there can be no permanent friends either. It is useless to try to hold back the cold realities committed for a country’s national interest with the loyalty and human feeling of “the Eastern Land of Courtesy.” People like us have no ruler for measuring where a bribe ends and a gift begins, but it is baffling that we gave away what was ours and are still being cornered for it. The side that took the money is the side shouting.",
        "I mean to believe our honest government. I want to believe our government’s claim that the lobbying of the U.S. Congress had nothing to do with it and was done by Park Tong-sun on his own account. All I ask is that it never, never betray the trust that a naive person like me places in the government. We could not help being astonished when we heard how a man who had served as our government’s director of the Korean Central Intelligence Agency testified incoherently before the U.S. Congress. What astonished us was not whether his testimony was true.",
        "What astonished us was how a man so lacking, as a human being and as a member of this people, could have held such a position, and how many good citizens must have been sacrificed while a man who betrayed his post, his country and his people headed so weighty an agency.",
        "Of course, those of us who are governed have no way of knowing the back garden of power. We cannot know the structure by which people cling together and then fall apart, or how and why it happens. All we can infer, say and worry about is the question whether the people working in the power agencies at every level today are all persons we can trust.",
        ("h", "4"),
        "These days I am afraid to open the newspaper, because I do not know what horrible thing will have happened now. The explosives blast at Iri station, the miners buried at the Jangseong coal mine, the train collision at Jitan station, the fire at an industrial complex, the fire at some market, and so on: it was a year of one safety accident after another. Not acts of heaven and earth like last summer’s flood on the Anyang stream, but disasters caused by nothing but human carelessness. How many lives and how much property did they take? Why on earth must people suffer such huge losses in a single moment, after working with blood and sweat to escape poverty and live well? Accidents of every kind grow larger by the day. That our rate of traffic accidents and of the deaths and injuries they cause is the highest in the world is shameful, but before that it is a grave matter. Compared with countries like Japan or the United States, our accident rate is 25 times higher and our death rate 44 times higher. What does this mean?",
        "There is no need to ask further. Is it not the result of disregarding human dignity? Should a person’s worth be this cheap? It is the frightening result of disregarding human life while running bloodshot after the accumulation of material output (<em>mullyang</em>, <span lang=\"zh-Hant\">物量</span>). One day last September more than 7,800 children came down with mass food poisoning from bad school-lunch bread (surely the first time such a thing has happened since Dangun), and one child, pitifully, died. Stories of polluted food are nothing new.",
        "And because these things arise less from the mistakes of a few people than as cause and effect from corruption tangled into the structure, we are led to look back at ourselves today.",
        "Take the explosion at Iri station. Everyone is pinning all the responsibility on one escort, but he only showed a possibility that was fully present to go off here and there countless times; its structural background is scattered everywhere. We must see clearly where the vicious circle comes from, in which rescuers at a mine accident themselves have to be rescued.",
        "In the film <cite>The Towering Inferno</cite>, on the day of a party celebrating the completion of a 135-story building, the gauges in the building’s central control room show several places where the lights have not come on. Somewhere in the huge building the wiring has gone wrong. Finally a fire breaks out in a room on the 81st floor, and the alarms and sprinklers do not work. Even as the fire spreads and reaches a dangerous stage, the building’s owner, drunk on his own face and self-display, makes little of it.",
        "The cause of the accident was that the owner’s son-in-law, a young electrical contractor, did not use wire of the gauge specified in the design but used thinner wire and pocketed the difference. When the fire spreads through the whole building, it turns into a giant monster and takes many lives. As the original title has it, the building becomes a burning inferno.",
        "Watching this film, we not only recalled the Daeyeongak fire on a Christmas Eve some years ago, but could not help thinking about something like the root cause of the many disasters in our country this year.",
        "Each time we suffer disasters like these, we cannot help asking: modernization for whom, and economic development for what?",
        "For people to live as human beings, the dignity of life must come before everything. When precious human life is used as a means for the accumulation of material output, the disasters we must suffer can only set new records as the days go by.",
        ("box", ["<em>Boxed on p. 27, signed Hanshan (<span lang=\"zh-Hant\">寒山</span>), with a Korean rendering beneath:</em>",
                 "A white crane, a bitter peach in its beak,<br />flies a thousand <em>li</em> and rests once.<br />It means to go to Penglai Mountain<br />and make this its provision.<br />Before it arrives its feathers break and fall;<br />parted from the flock, its heart aches.<br />It wants to go back to its old nest,<br />but its wife and young do not know it."]),
        ("h", "5"),
        "For a while it was reported that the universities had expelled the “senseless” students and, through the work of faculty reappointment, cut away a good many of the professors to be cut, so that an atmosphere for study was being nicely established.",
        "These days there is not enough type (<em>hwalja</em>, <span lang=\"zh-Hant\">活字</span>), so that, so to speak, it is an age in which what people mean cannot be properly set in type. As the “Letter to the Ssi’al” said, it is a reality in which “a person who speaks must first throw away a thousand words inside himself before saying one, and a person who writes must first cut away a hundred lines with his own hand before writing one.”",
        "A closed society is a society where speech is shut; an open society is a society where speech is open. If our national strength has grown so high that foreign countries look on it with envy, should we not also live saying what we have to say, as others do? Our feet have stood on the highest summit in the world (Everest). This is something for all of us to think about.",
        "Not long ago the newspapers reported something said by a French journalist who had come to our country, and it seemed worth listening to. Should the tower we built with our blood and sweat collapse so easily? Words are nothing more than a figure of speech, and one need not be too bound by words someone chattered freely. Yet somehow those words are still ringing in the ear inside my ear today.",
        ("h", "6"),
        "Wait now, what else happened? Right, the story of that swindler: the news that he dressed up a perfectly ordinary Korean as an Arab and even staged a joint-venture signing ceremony. When I saw the photograph in the newspaper of the swindler Roh (<span lang=\"zh-Hant\">盧</span>) having his Korean underling disguised as a Saudi Arabian and holding a signing ceremony for a Saudi joint-venture factory, I wept for the reality of this land rather than laughed.",
        "They handed over two billion won of raw silk without checking whether any of it was true, on nothing but empty rumor. How can this be? The people who trumpet at every opportunity that the agricultural cooperative (Nonghyeop) belongs to the farmers handed an enormous fortune, made from farmers’ blood and sweat, over to a mere swindler. Is the cooperative an organization for farmers after this? They take collateral on this and that before lending farmers a pittance for farming, yet they treated a man like a savior just because he was dressed up as an Arab. What does this say?",
        "Verily, verily I say unto you: who will show the sign of repentance? Who will grant leniency?",
        "As one member of a people sharing pain and joy and living together in this age and this society, I cannot help worrying about our reality in 1977. It is depressing, depressing.",
        ("box", ["<em>Boxed on p. 28, in the same column:</em> “We apologize to the author. <em>Ssi’al-ui Sori</em>.”"]),
    ],
    ko=[
        ("h", "1"),
        "사람이 산다는 것은 비슷비슷한 되풀이같지만, 적어도 현존재인 이 육신을 가지고서는 또 일회적인 생이기 때문에 절대적이다. 이렇듯 존귀한 삶이 밝고 당당한 경우는 빛이 나서 이웃에까지도 두루 환하게 비추게 된다. 그러나 어둡고 병들어 있다면 그들이 몸담아 살고있는 사회도 암담하지 않을 수 없다.",
        "이렇게 살기 좋은 세상을 너희는 어째서 어둡고 병들어 있는 것으로만 보려느냐고 대들 무류들이 없지 않겠지만, 우리들이 날이날마다 보고 듣고 부딪쳐온 지난 한해의 실상은, 그 어느 해 보다도 막막하고 숨막힌 것이었다.",
        "만약 우리들에게 건망증이라는 망각의 뜰이 없었다면 대부분이 정신병 환자가 되지 않았을까 싶다. 아니, 어쩌면 오늘 이땅의 우리들은 모두가 정신적인 질환을 앓고 있을지도 모른다. 상식보다는 비상식이 정상이 아닌 비정상이 우리들을 둘러싸고 있는 이 지역의 공기이기 때문이다. 이 글을 쓰고있는 필자의 심경 또한 암담하기 이를데 없다.",
        ("h", "2"),
        "1977년도 변함없이…… 해가 뜨고 날이 저물어 간다.",
        "한때 정가에서는 개전(改悛)의 정(情)과 관용(寬容)이란 말이 오고간 적이 있었다. 말인즉은, 집권층에서 구속된 인사들이 개전의 정을 보인다면 관용을 베풀 수도 있다는 것. 필자는 그 무렵 언어의 혼란을 적잖이 느꼈었다. 요즘의 말 뜻이 옛날과는 달리 엉뚱하게 변질되어 버린 줄을 모르는 바 아니지만 전후 모순의 언어 표현에 어리둥절하지 않을 수 없었다.",
        "관용이란 말뜻은 강자가 약자에게 보이는 너그러운 아량이다. 너그러운 아량에는 조건이 따르지 않는다. 무조건 베풀거나 너그럽게 받아들이는 것이 곧 관용의 참뜻이다. 그런데 베풀기도 전에 조건부터 내세우는 것은 관용이 아니다. 동서고금을 두고 권력을 휘두르는 사람들의 의사표시란게 대개 그러긴 하지만 관용을 보였으면 보였지 ‘베풀 수도 있다’는 말은 또 무슨 뜻인가. 관용이란 인색과는 정반대의 뜻인데, 한없이 너그러워야 할 데에 가서도 인색을 드러내고 있다.",
        "칼자루를 쥔 쪽에서 아량을 보이지 않고 칼끝에 서 있는 사람들더러 아량을 베풀어달라는 말밖에 안된다. 너그럽게 받아들임으로써 보일 개전의 정이 있다면 보이는 것이 순서 아니겠는가.",
        "집권층에서 지각이 없는(沒知覺) 일부를 두고 끝내 인색하게 관용을 보이지 않고 만 것은 심히 유감스러운 일로 기억된다.",
        "예전부터 관용은 제왕(帝王)의 덕으로서 갖추지 않으면 안될 것으로 여겨져 왔다. 남의 나라 역사는 차치하고라도 고구려, 백제, 신라의 제왕들, 또는 고려, 조선에 이르기까지, 더러는 악질적인 폭군이나 어리석은 군주가 없었던 것은 아니지만 대개는 어진 군주들이 이 겨레를 다스려 왔었다. 그들은 강압적인 힘을 가지고 통치한 것이 아니라 관용의 덕으로써 어진 정사를 행했던 것이다. 그러기에 민중들은 나라 일이 곧 내 일임을 확신하게 되어 어려운 국난도 그때마다 무난히 극복할 수 있었던 것이다. 너그러운 관용 앞에서는 의리를 저버릴 수 없는 법이다. 다스리는 사람들의 관용이 아쉽고 아쉬운 오늘의 우리 현실이다.",
        ("h", "3"),
        "77년 우리 기억의 전경을 가득 채우고 있는 일 중의 하나는, 미지상군 철수와 미의회 로비활동에 대한 잡음. 이 나라 사람이면 너나 할것없이 귀에 못이 박히도록 들어왔고 지금도 듣고 있고 앞으로도 계속 들어야 할 씁쓸한 사연이다. 미국 아니면 이 나라가 하루 아침에 곧 쓰러질 것처럼 익혀왔던 우리들의 환상이 이제는 서서히 깨어나고 있는 점으로 봐서는 차라리 다행한 일이라 여겨진다. 미지상군 철수의 이유가 어디에 있건간에 반만년의 역사를 가진 자주 민족이라면 대외의존에서 탈피, 이제는 제 힘으로 설 때도 되지 않았는가. 더 이상 어디에 빌붙고 기대야 한단 말인가.",
        "국제사회에서는 영원한 적국이 없듯이 영원한 우방도 있을 수 없다. 자국의 국가이익을 위해서 자행되는 비정한 현실을 ‘동방예의지국’의 의리나 인정으로 붙들려 해봤자 될 수 없는 일이다. 뇌물과 선물의 한계를 우리같은 민중의 자로는 잴 수 없지만, 제것 주고도 몰리고 있으니 알다가도 모를 일이다. 받아 먹은 쪽에서 도리어 큰소리를 치고 있으니까.",
        "나는 정직한 우리 정부의 말을 믿어보려고 한다. 미의회의 로비활동은 우리 정부와는 전혀 관계없이 박동선 개인의 입장에서 한 일이라는 우리 정부의 주장을 믿고 싶다. 바라는 것은, 정부에 대한 나 같이 철없는 사람의 신뢰를 결코 결코 저버리지 말라는 부탁이다. 우리나라 정부의 전 중앙정보부장을 지낸 자가 미국의회에서 횡설수설 증언한 사연을 듣고 우리는 놀라지 않을 수 없었다. 우리가 놀란 것은 그자가 증언한 사실여부에 있지 않다.",
        "우리가 놀란 것은 어떻게해서 인간적으로나 민족적인 처지에서 그토록 덜된 자가 그런 자리에 있었느냐는 것이다. 자기의 직책과 나라와 겨레를 배신한 자가 그런 막중한 기관의 책임자로 있는 동안 얼마나 많은 선량한 시민들이 희생을 당했겠느냐는 것이다.",
        "물론, 다스림을 받는 우리네 입장으로는 권력의 뒷뜰을 알길이 없다. 밀착됐다가 떨어져나가고 하는 그런 작용이 어째서 무엇 때문에 이루어지는지 그 구조를 알수 없다. 다만 우리가 미루어 알 수 있고 말할 수 있고 우려되는 것은, 현재의 각계각층의 권력기관에 종사하고 있는 사람들을 우리가 다 신뢰할 수 있는 인격체들일까 하는 의문이다.",
        ("h", "4"),
        "요즘은 신문을 펼쳐보기가 두렵다. 무슨 또 끔찍한 일이 터져 있을지 모르기 때문이다. 이리역 화약폭발 사고며, 장성 탄광의 광부매몰 사고 또는 지탄역 열차충돌 사고, 공업단지의 화재며 무슨 시장의 화재 등등…각종 안전 사고가 뒤를 이어 일어난 한해였다. 지난 여름 안양천 수해 처럼 천지 이변도 아닌, 오로지 인간의 부주의로 일어난 재난이 얼마나 많은 목숨과 재산을 앗아갔던가. 가난을 벗고 잘 살아 보려고 피땀 흘려 일한 보람도 없이 한 순간에 막심한 피해를 입지 않을 수 없는 까닭이 도대체 어디에 있단 말인가. 각종 사고는 날이 갈수록 대형화되고 있다. 교통사고며 거기에서 오는 사상(死傷)율이 세계 제일이라니 부끄러운 일이기에 앞서 실로 큰일이 아닐 수 없다. 일본이나 미국 같은 경우에 비하면 사고율이 25배이고 사망율은 44배라니, 이것은 뭘 뜻하고 있는 것일까.",
        "더 물을 것도 없이, 인간의 존엄성을 무시한 데서 온 결과 아니겠는가. 사람값이 이토록 헐해서야 되겠는가. 물량(物量)의 집적(集積)만을 위해 혈안이 된 나머지 인간의 생명을 무시한 데서 온 가공할 결과인 것이다. 지난 9월 어느 날은 불량급식빵을 먹고 7,800여명이나 되는 어린이들이 집단 식중독을 일으켜 고생했고(단군이래 이런 일은 처음일 것이다) 그중 한 아이는 애처롭게도 죽고 말았다. 공해 식품의 이야기는 어제 오늘의 일이 아니다.",
        "그런데 이와같은 일들이 어느 몇 사람의 과실에서라기보다 구조적으로 얽히고설킨 비리(非理)에서 야기된 인과관계라는 점에 오늘의 우리 스스로를 되돌아 보게 되는 것이다.",
        "가령, 이리역 화약폭발 사고만 하더라도 호송원 한사람 한테 모든 책임이 있는 것처럼 몰아붙이고들 있지만, 그는 여기저기서 수없이 터질수 있는 충분한 가능성을 보였을 뿐, 그 구조적인 배경은 곳곳에 산재해 있다. 탄광 사고의 구조원이 다시 구조되어야 할 악순환의 원천이 어디에 있는지를 우리는 바로 보아야 한다.",
        "‘타워링’이란 영화에서, 135층이나 되는 거대한 건물의 완공을 기념하는 파티가 있던 날, 건물안에 있는 중앙감시실 계기에 의하면 몇군데 불이 안들어 온 곳이 보인다. 이 거대한 건물의 어느 구석에선가 전기배선에 이상이 생긴 것이다. 마침내 81층의 한 방에서 불이 일어나고, 경보장치 소화장치가 말을 안듣는다. 불은 점점 번져 위험상태에 이른데도 건물주인은 자신의 체면과 자기과시에 도취되어 대단치 않게 여긴다.",
        "사고의 원인은 건물주인의 사위가 되는 젊은 전기공사 시공자가 전선의 굵기를 설계에 지시된 규격대로 쓰지 않고 가는 것을 사용하여 그 차액을 착복한데에 있었다. 거대한 건물 전체에 불이 번지자 그것은 거대한 괴물로 바뀌어 많은 인명을 앗아간다. 원제(原題)대로 불타는 연옥이 된다.",
        "이 영화를 보면서 우리는 몇해전 크리스마스 이브에 일어난 대연각 화재사건이 연상됐을 뿐 아니라 이 한해 동안 우리나라에서 일어난 각종 재해의 근본적인 요인같은 것을 생각하지 않을 수 없었다.",
        "이와같은 재난을 당할 때마다 우리는 묻지 않을 수 없다. 누구를 위한 근대화며 무엇을 위한 경제발전인가고―.",
        "사람이 사람답게 살려면 무엇보다도 생명의 존엄성을 우선시켜야 한다. 인간의 고귀한 생명이 물량의 집적을 위한 수단으로 쓰일 때 우리가 겪어야 할 재난은 날이 갈수록 그 기록을 새롭게 할 수밖에 없을 것이다.",
        ("box", [HANSHAN_ZH, HANSHAN_KO]),
        ("h", "5"),
        "한동안 대학은 몰지각한 학생들을 퇴학시키고 교수 재임명의 작업을 통해 떨어낼 교수를 어지간히 떨어내어 면학 분위기가 잘 조성되고 있는 것으로 전해졌었다.",
        "요즘은 활자(活字)가 모자라 인간의 뜻을 제대로 활자화할 수 없는, 말하자면 그런 시대다. ‘씨올에게 보내는 편지’에서 언급했듯이, “말을 하는 사람은 한 마디 말을 하기 전에 천마디 말을 제 속에서 먼저 버려야 하고, 글을 쓰는 사람은 한 줄 글을 쓰자면 백줄을 제손으로 우선 깎아버리지 않으면 안될” 현실인 것이다.",
        "막힌 사회는 곧 말문이 막힌 사회요, 열린 사회는 곧 말문이 열린 사회를 가리킨다. 우리 국력이 외국에서도 선망의 눈으로 바라볼 만큼 고도로 성장했다면 우리도 남들처럼 할 말은 좀 하고 살아야 되지 않겠는가. 우리들의 발은 세계의 최정상(에베레스트)을 밟았는데, 다같이 생각해 볼일이다.",
        "얼마전 우리 나라에 온 프랑스의 어떤 언론인이 한 말이라고 신문에 보도되었었는데, 귀기울여 볼만한 말인 것 같았다. 우리가 피땀 흘려 쌓아 놓은 공든 탑이 그렇게 간단히 무너져서야 되겠는가. 말이란 하나의 비유에 지나지 않는다. 또 남이 자유롭게 지껄인 말을 가지고 너무 얽매일 것도 못된다. 그러면서도 어쩐 일인지 그 말이 오늘 까지도 내 귓속의 귀를 울리고 있다.",
        ("h", "6"),
        "가만 있자, 그리고 또 무슨 일이 있었더라? 옳지 그 사기꾼 이야기. 멀쩡한 한국인을 아랍인으로 꾸며 합작조인식까지 연출했다는 소식. 사기한 노(盧)가가 그의 하수인인 한국인을 사우디아라비아 사람으로 분장시켜 한 사우디 합작공장 설립 조인식을 한 사진을 신문에서 보았을 때 웃음보다는 이 땅의 현실에 눈물이 났다.",
        "사실 여부를 알아보지도 않고 헛소문만 믿고 20억원 어치의 생사(生絲)를 선뜻 내주었다니 이럴 수 있는가. 농협은 농민의 것이라고 기회있을 때마다 나팔을 분 그들이 농민의 피땀으로 이루어진 막대한 재산을, 한낱 사기꾼에게 몽땅 갖다 바쳤다니, 이러고도 농협은 농민을 위한 조직체란 말인가. 농민들에게 농사자금을 쬐끔 빌려주면서도 이것 저것 담보를 잡는 그들이 아라비아사람으로 분장만 하여도 구세주 대하듯 했다니, 이것은 무엇을 말함인가.",
        "진실로 진실로 니라노니, 개전의 정을 보일 자 그 누구이뇨? 관용을 베풀 자 어느 사람이뇨?",
        "이 시대 이 사회에서 괴로움과 기쁨을 나누면서 함께 살고 있는 한 겨레의 자격으로 77년의 우리 현실을 걱정하지 않을 수 없다. 우울하고 우울하다.",
        ("box", ["筆者에게 사과드립니다. <br />씨올의 소리社"]),
    ],
    notes=[
        ("Not in Yeo Taedong’s 2021 inventory",
         "Yeo Taedong’s 2021 study states that Beopjeong published nothing in <em>Ssi’al-ui Sori</em> in 1977 (<em>Journal of Buddhism and Society</em> 13:1, p. 74). This issue’s table of contents lists <span lang=\"ko\">1977年을 돌아보며 … 法頂 · 23</span> in the year-end special section, and the essay carries his byline."),
        ("The editors’ apology",
         "A box on p. 28, set inside Beopjeong’s final column, reads <span lang=\"ko\">筆者에게 사과드립니다. 씨올의 소리社</span> (“We apologize to the author. <em>Ssi’al-ui Sori</em>”). The issue does not say what the apology is for. In section 5, Beopjeong introduces a remark by a French journalist as worth hearing, but the remark itself never appears in the printed text."),
        ("Quotations and boxed poem",
         "The quotation in section 5 comes from the issue’s opening “Letter to the Ssi’al” (<span lang=\"ko\">씨올에게 보내는 편지</span>), “Let Us Sing a Sad Song” (<span lang=\"ko\">슬픈 노래를 부르자</span>, p. 4). The closing “Verily, verily” echoes the Korean Bible’s <span lang=\"ko\">진실로 진실로 … 이르노니</span>. The Hanshan poem on p. 27 is boxed within Beopjeong’s pages; the issue does not say who chose it. Its text is transcribed as printed."),
        ("Readings and misprints",
         "Kept as printed: <span lang=\"ko\">무류들</span> (for <span lang=\"ko\">무리들</span>, “people”), <span lang=\"ko\">니라노니</span> (for <span lang=\"ko\">이르노니</span>), and in the boxed Korean rendering <span lang=\"ko\">두룸</span> and <span lang=\"ko\">도리켜</span>. <span lang=\"ko\">시장</span> (market) in section 4 is partly blurred in the scan."),
    ],
)

for d in (JUL, DEC):
    build(d)


# ------------------------------------------------ parallel layout (2026-11-28 redesign)
HEAD2 = HEAD.split('    <section class="research-head"')[0] + """    <header class="doc-head has-plate">
      <div>
        <h1 id="doc-title">{h1}</h1>
        <p class="doc-meta">{scope}</p>
        <p class="doc-jump"><a href="#text">Text</a> <a href="#notes">Notes</a> <a href="#scan">Page scans</a> <a href="{issue_url}">Full issue on ssialsori.org ↗</a></p>
      </div>
      <figure class="doc-plate"><img src="images/dancheong-panels.jpg" alt="Painted dancheong ceiling panels: a lotus rosette, a blue peony and a crane" width="860" height="295" /></figure>
    </header>
"""

PAR = """
    <section id="text" class="doc-section" aria-label="Text">
      <input type="checkbox" id="show-ko" class="show-ko" />
      <label for="show-ko" class="show-ko-label">Show Korean</label>
      <div class="parallel">
        <div class="pr pr-head"><div class="en">English translation</div><div class="ko">Korean, as printed in {date}</div></div>
{rows}
      </div>
    </section>
"""

def _dim(img):
    from PIL import Image
    return Image.open(SITE / 'images' / img).size

def build_parallel(d):
    rows = "\n".join(
        f'        <div class="pr"><div class="en">{paras([e], "")}</div><div class="ko" lang="ko">{paras([k], "")}</div></div>'
        for e, k in zip(d["en"], d["ko"]))
    figs = "\n".join(
        f'        <a href="images/{img}"><figure><img width="{_dim(img)[0]}" height="{_dim(img)[1]}" src="images/{img}" alt="{html.escape(d["alt"])}, page {pg}" loading="lazy" decoding="async" /><figcaption>p. {pg}</figcaption></figure></a>'
        for img, pg in d["imgs"])
    notes = "\n".join(f'        <div class="note"><h3>{h}</h3>{p if p.startswith("<ul>") else "<p>" + p + "</p>"}</div>' for h, p in d["notes"])
    page = HEAD2.format(base=BASE, img0=d["imgs"][0][0], issue_url=d["issue_url"], **{k: d[k] for k in ("title", "desc", "slug", "h1", "scope")})
    page += PAR.format(date=d["print_date"], rows=rows)
    page += f"""
    <section id="notes" class="doc-section" aria-labelledby="h-notes">
      <h2 id="h-notes">Notes</h2>
      <div class="notes">
{notes}
      </div>
    </section>

    <section id="scan" class="doc-section" aria-labelledby="h-scan">
      <h2 id="h-scan">Page scans <span class="ko" lang="ko">{d["scan_ko"]}</span></h2>
      <div class="thumbs">
{figs}
      </div>
    </section>
"""
    page += "  </main>" + NOTES.split("  </main>")[1]   # footer, shared with the old layout
    (SITE / f'{d["slug"]}.html').write_text(page)
    print("wrote (parallel)", d["slug"])
