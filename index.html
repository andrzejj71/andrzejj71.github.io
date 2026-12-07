<!DOCTYPE html>
<!--
  NBA - Stats. Założenia:
  - Obliczenia (model, kursy, podatek, strefa czasowa, escapowanie) są w osobnym bloku skryptu o id nba-core
    i mają testy: node tests/test_core.js. Stałe modelu opisane w NBA.core.CFG.
  - Model statystyk gracza: rozkład ujemny dwumianowy (rozrzut wyników NBA jest większy niż w Poissonie),
    z zakresem niepewności = średnia ± błąd standardowy. „Value ✓” tylko gdy EV ≥ 5% przy dolnej granicy
    i gracz ma co najmniej 8 meczów. Sumy punktów drużyn: rozkład normalny.
  - Daty meczów w czasie wschodnim USA z uwzględnieniem czasu letniego (Intl, strefa America/New_York).
  - Kupon zapisuje szansę z chwili dodania typu; typy wiąże po id gracza. Typy na tę samą statystykę
    są blokowane, typy z tego samego meczu – oznaczane (są powiązane, nie niezależne).
  - Log sezonu graczy jest w osobnym players_log.json, wczytywanym dopiero przy pierwszej potrzebie.
  - Kolory drużyn: oficjalne barwy w TEAM_COLORS; przy podobnych kolorach druga drużyna dostaje zapasowy.
  - Godziny meczów: format 12-godzinny (AM/PM) w strefie czasowej przeglądarki.
-->
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>NBA - Stats</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700;800&family=Inter:wght@400;500;600;700;800&display=swap">
<style>
/* =====================================================================
   NBA - Stats – arkusz stylów
   Kolejność: 1 zmienne · 2 podstawy · 3 układ · 4 wspólne komponenty ·
   5 karta gracza · 6 sekcja drużyn (#p2) · 7 prawa kolumna (Top 3, kupon,
   kalkulator, mecze) · 8 stany (ładowanie, zwinięte) · 9 ruch ·
   10 ekrany ≤1000 / ≤640 / ≤360 px.
   Zasady: kolory i czcionki tylko przez zmienne, bez !important,
   animacje wyłącznie przy prefers-reduced-motion: no-preference.
   ===================================================================== */

/* ---------- 1. Zmienne ---------- */
:root{
  --bg:#07070b; --card:#101017; --card2:#17171f; --hover:#1e1e28;
  --line:#23232e; --line2:#30303d; --line3:#464657;
  --card-top:#15151e;                 /* górna krawędź gradientu kart */
  --court:#ffffff17;                  /* linie parkietu */
  --text:#f4f4f5; --mute:#8e8e99; --gold:#f4f4f5;
  --hit:#1fae74; --miss:#e04848; --orange:#ff9f43; --amber:#ffc233; --sky:#6cb6ff;
  --violet:#7c5cff; --vio2:#a78bfa; --vsoft:#7c5cff24;
  --violet-fill:#6d4df2;               /* wypełnione przyciski: biały tekst ma kontrast 5,3:1 */
  --vio-hover:#7c5cff;
  --pop:#15151a; --tip:#1b1b21; --skel1:#16161b; --skel2:#1d1d23; --skel3:#18181d;
  --f-ui:Inter,system-ui,sans-serif;
  --f-num:"Barlow Condensed","Arial Narrow",sans-serif;
  --r-sm:8px; --r-md:12px; --r-lg:14px; --r-xl:20px; --r-pill:999px;
  --hit-grad:linear-gradient(180deg,#34d399,#178a5c);
  --miss-grad:linear-gradient(180deg,#f26b6b,#b33434);
  --pressed-bg:linear-gradient(180deg,#7c5cff33,#7c5cff1a);
  --pressed-shadow:inset 0 0 0 1px #7c5cff40,0 0 18px -6px #7c5cff;
  color-scheme:dark;
  box-sizing:border-box;
  padding-top:env(safe-area-inset-top,0px);
  padding-bottom:env(safe-area-inset-bottom,0px);
}

/* ---------- 2. Podstawy ---------- */
*{box-sizing:border-box}
html{scroll-padding-top:env(safe-area-inset-top,0px);-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{
  margin:0; display:flex; justify-content:center; padding:20px 12px 40px;
  background:radial-gradient(1100px 520px at 50% -180px,#1b1433 0%,transparent 65%) no-repeat,var(--bg);
  background:
    radial-gradient(700px 420px at 8% -120px,color-mix(in srgb,var(--ca,#7c5cff) 16%,transparent),transparent 70%) no-repeat,
    radial-gradient(700px 420px at 92% -120px,color-mix(in srgb,var(--cb,#7c5cff) 16%,transparent),transparent 70%) no-repeat,
    radial-gradient(1100px 520px at 50% -200px,#1b1433 0%,transparent 65%) no-repeat,
    var(--bg);
  background-attachment:fixed;
  color:var(--text); font:500 15px/1.4 var(--f-ui); letter-spacing:-.005em;
}
h1,.num,.big{margin:0;font-family:var(--f-num);font-weight:800}
h1{font-size:44px;line-height:1.02}
img,svg{max-width:100%}
.mute{color:var(--mute)}
.pos{color:var(--hit)}
.neg{color:var(--miss)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
button,.sugb,.gm,.pl[role="button"],.tpb{-webkit-tap-highlight-color:transparent;touch-action:manipulation}
/* ukryte przyciski wczytywania plików (strona wczytuje dane sama) */
.load2,#loadBtn,#teamBtn,#allBtn,#allFile{display:none}

/* ---------- 3. Układ ---------- */
.app{width:min(97vw,1780px);margin:0 auto}
.top{
  position:sticky; top:10px; z-index:30;
  display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:12px 20px;
  margin:0 0 16px; padding:12px 16px;
  background:#101017d9; border:1px solid var(--line); border-radius:var(--r-xl);
  -webkit-backdrop-filter:blur(14px) saturate(1.2); backdrop-filter:blur(14px) saturate(1.2);
  box-shadow:0 12px 30px -18px #000;
}
.brand{display:flex;align-items:center;gap:14px;min-width:0}
.bico{
  width:44px; height:44px; flex:0 0 auto; display:grid; place-items:center;
  border-radius:50%; color:#fff;
  background:radial-gradient(circle at 35% 30%,#9d85ff,var(--violet) 55%,#4b2fd6);
  box-shadow:0 8px 22px -8px #7c5cffcc,inset 0 -3px 6px #0004;
}
.bico .blogo{display:none}
/* własne logo: plik img/nba.png w repozytorium; gdy go nie ma, zostaje ikona piłki */
.bico:has(.blogo){width:auto;height:52px;padding:0;background:none;box-shadow:none;border-radius:0}
.bico:has(.blogo) svg{display:none}
.bico:has(.blogo) .blogo{display:block;width:auto;height:52px;max-width:120px;object-fit:contain;filter:drop-shadow(0 6px 14px #0008)}
.ttl{font:800 28px/1 var(--f-num);letter-spacing:.01em}
.load{display:flex;align-items:center;flex-wrap:wrap;gap:10px;margin:14px 4px 0}
.top .load{margin:0}
#loadMsg.warnmsg{color:var(--orange);font-weight:600;font-size:13px}

.dash{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;width:100%;margin:0 auto;align-items:stretch}
.col{display:flex;flex-direction:column;gap:16px;min-width:0}
.col>.card:last-child{flex:1}
.col>#cmpCard:last-child{flex:0 0 auto}   /* porównanie kończy się z treścią, bez pustego dołu */
#p2{display:contents}

.card{
  position:relative; padding:22px; scroll-margin-top:90px;
  background:linear-gradient(180deg,var(--card-top),var(--card) 140px); border:1px solid var(--line); border-radius:var(--r-xl);
  box-shadow:inset 0 1px 0 #ffffff0d,0 24px 48px -30px #000;
}
/* pasek w kolorach drużyn nad kartą (--acc ustawia JavaScript) */
.card::before{
  content:""; position:absolute; left:28px; right:28px; top:-1px; height:3px; z-index:1;
  border-radius:0 0 4px 4px; background:var(--acc,transparent);
}
.sugh{margin:0 0 6px;font:700 18px var(--f-ui);letter-spacing:-.015em;color:var(--text)}
.card>small.mute{display:block;max-width:62ch;font-size:13px;line-height:1.5}

.bnav{display:none}

/* ---------- 4. Wspólne komponenty ---------- */
/* ramka z treścią */
.box{padding:14px;background:#ffffff05;border:1px solid var(--line);border-radius:var(--r-lg)}

/* przyciski „pigułki” */
.ld,.tabs button,.modes button:not(.addp),.ctrl button,.dayseg button,.bnav button{
  background:var(--card2); color:var(--text); border:1px solid var(--line2); border-radius:var(--r-md);
  font-family:var(--f-ui); font-weight:600; cursor:pointer;
}
.ld{padding:8px 14px;font-size:15px}
.ld:hover,.tabs button:hover,.modes button:not(.addp):hover,.ctrl button:hover,.bnav button:hover{background:var(--hover);border-color:var(--line3)}
.tabs button[aria-pressed="true"],.modes button[aria-pressed="true"],.ctrl button[aria-pressed="true"],.dayseg button[aria-pressed="true"]{
  background:var(--pressed-bg); border-color:var(--violet); color:#fff; box-shadow:var(--pressed-shadow);
}
/* przycisk akcji (+ Value, + Kupon) */
.addp{
  padding:7px 16px; cursor:pointer;
  background:var(--violet-fill); color:#fff; border:1px solid var(--violet-fill); border-radius:var(--r-md);
  font:700 14px var(--f-ui); box-shadow:0 6px 18px -8px #7c5cff;
}
.addp:hover{background:var(--vio-hover)}
.ld:focus-visible,.tabs button:focus-visible,.modes button:focus-visible,.ctrl button:focus-visible,.dayseg button:focus-visible,
.addp:focus-visible,.sugb:focus-visible,.gm:focus-visible,.tpb:focus-visible,.pl[role="button"]:focus-visible,.adjt input:focus-visible{
  outline:2px solid var(--vio2); outline-offset:2px;
}
/* przycisk „×” */
.leg .x,.vhead .x{
  flex:0 0 auto; width:32px; height:32px; cursor:pointer;
  background:transparent; color:var(--text); border:1px solid var(--line); border-radius:var(--r-sm);
}

/* pola tekstowe */
.search input,#p2 .sels input,#p2 select,.vodds,.sodds{
  width:100%; color:var(--text); background:var(--card2); border:1px solid var(--line2); border-radius:var(--r-md);
}
.search input{
  padding:12px 14px 12px 42px; font:600 16px var(--f-ui);
  background:var(--card2) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%238d8da3' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath d='m20 20-3.5-3.5'/%3E%3C/svg%3E") no-repeat 14px 50%/18px;
}
.search input:focus-visible,#p2 .sels input:focus-visible,#p2 select:focus-visible,.vodds:focus-visible,.sodds:focus-visible{
  outline:2px solid var(--violet); outline-offset:1px; border-color:var(--violet);
}
.vodds.bad,.sodds.bad,.vodds.need{border-color:var(--miss)}

/* listy podpowiedzi (gracze, drużyny) */
.search{position:relative;margin-bottom:14px}
#sug,.sg{
  position:absolute; left:0; right:0; top:100%; z-index:5;
  max-height:240px; overflow-y:auto; list-style:none; margin:4px 0 0; padding:4px;
  background:var(--pop); border:1px solid var(--line2); border-radius:var(--r-lg); box-shadow:0 18px 40px -12px #000;
}
.sg{z-index:6}
.sg[hidden]{display:none}
#sug button,.sg button{
  display:flex; justify-content:space-between; align-items:center; width:100%; padding:9px 10px;
  text-align:left; cursor:pointer; color:var(--text); background:transparent; border:0; border-radius:var(--r-sm);
  font:600 15px var(--f-ui);
}
#sug button:hover,#sug button:focus-visible,.sg button:hover,.sg button:focus-visible{background:var(--vsoft);outline:none}
#sug .none{padding:9px 10px;color:var(--mute)}
.sgl{display:inline-flex;align-items:center;gap:10px;min-width:0}
.sgt{display:inline-flex;align-items:center;white-space:nowrap}

/* małe zdjęcie gracza i logo drużyny */
.mav{
  position:relative; flex:0 0 auto; display:inline-grid; place-items:center; overflow:hidden; vertical-align:middle;
  width:30px; height:30px; border-radius:50%; background:var(--card2); border:1px solid var(--line2);
  font:800 11px var(--f-num); color:var(--text);
}
.mav img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 12%}
.mav.tp{width:52px;height:52px;font-size:15px;border-width:1.5px}
.tlg{position:relative;display:inline-block;width:20px;height:20px;margin-right:6px;vertical-align:middle}
.tlg img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}

/* etykieta linii (POWYŻEJ 28.5) */
.pill{
  --pc:var(--hit);
  padding:2.5px 10px; color:var(--pc); border:1.5px solid var(--pc); border-radius:var(--r-sm);
  background:linear-gradient(180deg,color-mix(in srgb,var(--pc) 24%,transparent),color-mix(in srgb,var(--pc) 6%,transparent));
  box-shadow:0 4px 14px -8px var(--pc); font:800 18px/1.15 var(--f-num); letter-spacing:.02em;
}
.pill.under{--pc:var(--miss)}

/* kółko szansy / winrate (--p = procent, --rc = kolor) */
.ring{position:relative;display:grid;place-items:center;width:74px;height:74px;margin-left:auto;border-radius:50%;text-align:center}
.ring::before{
  content:""; position:absolute; inset:0; border-radius:50%;
  background:conic-gradient(var(--rc,var(--hit)) calc(var(--p,0)*1%),var(--line) 0);
  -webkit-mask:radial-gradient(circle,transparent 29px,#000 31px); mask:radial-gradient(circle,transparent 29px,#000 31px);
}
.ring::after{content:"";position:absolute;inset:8px;border-radius:50%;background:radial-gradient(circle,color-mix(in srgb,var(--rc,var(--hit)) 22%,transparent),transparent 70%);pointer-events:none}
.ring span{position:relative;z-index:1;font:800 24px var(--f-num)}
.ring small{display:block;font:600 10px var(--f-ui);color:var(--mute)}
@property --p{syntax:'<number>';inherits:true;initial-value:0}

/* nagłówek statystyki: tytuł + linia + kółko w jednym rzędzie */
.stat{
  --rc:var(--hit);
  display:flex; align-items:center; flex-wrap:nowrap; gap:14px; margin:18px 0 12px; padding:12px 14px 12px 18px;
  border:1px solid color-mix(in srgb,var(--rc) 28%,var(--line)); border-radius:var(--r-lg);
  background:
    radial-gradient(70% 140% at 100% 50%,color-mix(in srgb,var(--rc) 22%,transparent),transparent 70%),
    linear-gradient(100deg,#ffffff0a,#ffffff02 55%);
}
/* tytuł ma miejsce na ogonki liter (y, j, ę) – przy line-height:1 i overflow:hidden były ucinane */
.stat .big{padding:.04em 0 .1em}
.stat.swrap{flex-wrap:wrap}
.stat .big{
  flex:0 1 auto; min-width:0; overflow:hidden; white-space:nowrap; text-overflow:ellipsis;
  font-family:var(--f-num); font-size:40px; font-weight:800; line-height:1.05; letter-spacing:.005em; color:var(--gold);
}
.stat.swrap .big{overflow:visible}
.stat .pill,.stat .ring{flex:0 0 auto}
.stat .pill{white-space:nowrap;margin-bottom:-.05em}

/* wykres słupkowy */
.chart{position:relative;height:190px;padding-top:6px}
.bars{
  position:relative; display:flex; align-items:flex-end; gap:5px; height:150px;
  background:repeating-linear-gradient(0deg,#ffffff0a 0 1px,transparent 1px 37.5px);
}
.bar{
  position:relative; flex:1; height:100%;
  display:flex; flex-direction:column; justify-content:flex-end; align-items:center;
  font:800 15px var(--f-num);
}
.bar i{display:block;width:100%;border-radius:7px 7px 3px 3px;background:var(--hit-grad);box-shadow:inset 0 1px 0 #ffffff40;transform-origin:bottom}
.bar.miss i{background:var(--miss-grad)}
.bar span{color:var(--text)}
.bar.miss span{color:#d9a3a3}
.lbl{display:flex;gap:5px;margin-top:4px;font-size:10px;color:var(--mute)}
.lbl span{flex:1;text-align:center}
/* linia typu */
.thr{
  position:absolute; left:0; right:0; z-index:3; height:0; pointer-events:none;
  border-top:2px solid #fff; filter:drop-shadow(0 0 3px #000) drop-shadow(0 0 6px #ffffffa0);
}
/* wartość linii na jej prawym końcu */
.thr[data-lv]::after{
  content:attr(data-lv); position:absolute; right:-2px; top:-11px; padding:1px 7px;
  background:#fff; color:#0b0b12; border-radius:var(--r-pill); font:800 12px/1.4 var(--f-num); letter-spacing:.02em;
}
/* podpowiedź nad słupkiem – tylko najechanie, fokus z klawiatury albo przytrzymanie */
.bar[data-tip]:hover::after,.bar[data-tip]:focus-visible::after,.bar[data-tip]:active::after,
.mb[data-tip]:hover::after,.mb[data-tip]:focus-visible::after{
  content:attr(data-tip); position:absolute; left:50%; bottom:calc(100% + 8px); z-index:30; transform:translateX(-50%);
  padding:4px 8px; white-space:nowrap; pointer-events:none;
  background:var(--tip); color:var(--text); border:1px solid var(--line2); border-radius:var(--r-sm);
  box-shadow:0 10px 24px -8px #000; font:600 12px var(--f-ui);
}
.mb[data-tip]:hover::after,.mb[data-tip]:focus-visible::after{bottom:calc(100% + 4px);box-shadow:none}
@media (hover:none){.bar[data-tip]:hover:not(:active)::after{content:none}}

/* sterowanie linią */
.ctrl{display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:10px;margin-top:14px}
.ctrl button{padding:8px 14px;font-size:15px}
.line{min-width:44px;text-align:center;font:800 22px var(--f-num)}
.modes{display:flex;justify-content:center;flex-wrap:wrap;gap:8px;margin:12px 0 0}
.modes button:not(.addp){padding:8px 20px;font-size:15px}

/* kropki formy i odznaki */
.dots{display:flex;justify-content:center;align-items:center;gap:6px;margin-top:10px}
.dots i{
  --dc:var(--hit);
  display:block; width:11px; height:11px; border-radius:50%;
  background:radial-gradient(circle at 35% 30%,color-mix(in srgb,var(--dc) 45%,#fff) 0,var(--dc) 45%,color-mix(in srgb,var(--dc) 70%,#000) 100%);
  box-shadow:0 0 0 2px #ffffff0d,0 0 10px -2px var(--dc);
}
.dots i.l{--dc:var(--miss)}
.dots i:last-child{width:13px;height:13px;box-shadow:0 0 0 2px #ffffff26,0 0 12px -1px var(--dc)}   /* ostatni mecz wyróżniony */
.dots-inline{display:flex;margin:8px 0 0}
.badges{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.bdg{padding:2px 10px;border:1.5px solid var(--line);border-radius:var(--r-pill);font:700 12px var(--f-ui)}
.bdg.inj{color:var(--miss);border-color:var(--miss)}
.bdg.inj.doubt{color:var(--orange);border-color:var(--orange)}
.injw{margin-left:4px;color:var(--miss);font-weight:800}
.injw.doubt{color:var(--orange)}
.xwarn{margin:-2px 0 6px;font-size:12px;color:var(--orange)}
.offg{color:var(--orange);font-weight:700}

/* ---------- 5. Karta gracza ---------- */
.who{position:relative;isolation:isolate;display:flex;align-items:center;gap:20px;margin-bottom:6px}
.who>*{position:relative}
/* zdjęcie gracza: obramowanie z gradientem w barwie drużyny (--acc) + dopasowana poświata */
.avatar{
  --av:140px; --av-r:22px; --av-b:2px;
  position:relative; flex:0 0 auto; display:grid; place-items:center;
  width:var(--av); height:var(--av); border:var(--av-b) solid transparent; border-radius:var(--av-r);
  background:
    radial-gradient(85% 60% at 50% 0%,#ffffff17,transparent 72%) padding-box,
    linear-gradient(180deg,var(--card2) 18%,color-mix(in srgb,var(--acc,#7c5cff) 22%,var(--card2)) 62%,color-mix(in srgb,var(--acc,#7c5cff) 48%,var(--card2)) 100%) padding-box,
    linear-gradient(150deg,
      var(--acc,#7c5cff) 0%,
      color-mix(in srgb,var(--acc,#7c5cff) 60%,var(--line2)) 28%,
      var(--line2) 62%,
      color-mix(in srgb,var(--acc,#7c5cff) 35%,var(--line2)) 100%) border-box;
  font:800 26px var(--f-num); color:var(--text);
  box-shadow:0 18px 34px -22px #000;
}
/* poświata równo dookoła zdjęcia: zaokrąglony prostokąt w kształcie zdjęcia, rozmyty
   (okrągła poświata za kwadratowym zdjęciem wychodziła tylko na środkach boków) */
.avatar::before,.avatar::after{content:"";position:absolute;z-index:-1;pointer-events:none}
.avatar::before{
  inset:-8px; border-radius:calc(var(--av-r) + 8px);
  background:color-mix(in srgb,var(--acc,#7c5cff) 85%,transparent);
  filter:blur(14px);
}
.avatar::after{
  inset:-22px; border-radius:calc(var(--av-r) + 22px);
  background:color-mix(in srgb,var(--acc,#7c5cff) 38%,transparent);
  filter:blur(28px);
}
.avatar img{
  position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position:center 12%;
  border-radius:calc(var(--av-r) - var(--av-b));
}
#pname{font-family:var(--f-num);font-size:46px;font-weight:800;line-height:.98;letter-spacing:.005em}
#pname{overflow-wrap:anywhere}
.who>div:last-child{min-width:0}
.pnext{margin-top:3px;font-size:13px;color:var(--text)}

.tabs{
  display:grid; grid-template-columns:repeat(4,1fr); gap:4px; margin:22px 0 0; padding:4px;
  background:var(--card2); border:1px solid var(--line); border-radius:var(--r-lg);
}
.tabs button{padding:9px 4px;font-size:14px;line-height:normal;text-align:center;white-space:nowrap;background:transparent;border-color:transparent;border-radius:10px;color:#c9c9d6}
.tabs button:hover{background:#ffffff08;border-color:transparent;color:var(--text)}
.tabs button[aria-pressed="true"]{background:var(--violet-fill);border-color:var(--violet-fill);color:#fff;box-shadow:0 8px 18px -10px #7c5cff}

.trend{margin:-2px 0 12px;font-size:12px;line-height:1.45;color:var(--mute);text-align:center}
.trend b{color:var(--text)}

/* korekta za rywala (przełącznik) i zakres niepewności */
.adj{
  display:flex; align-items:center; flex-wrap:wrap; gap:4px 12px; margin:-6px 0 12px; padding:8px 10px;
  font-size:12px; background:#ffffff04; border:1px solid var(--line); border-radius:10px;
}
.adjt{display:inline-flex;align-items:center;gap:6px;font-weight:600;color:var(--text);cursor:pointer}
.adjt input{
  -webkit-appearance:none; appearance:none; position:relative; flex:0 0 auto; width:36px; height:20px; margin:0; cursor:pointer;
  background:var(--card2); border:1px solid var(--line2); border-radius:var(--r-pill);
}
.adjt input::before{
  content:""; position:absolute; top:2px; left:2px; width:14px; height:14px; border-radius:50%;
  background:var(--mute); box-shadow:0 1px 3px #0008;
}
.adjt input:checked{background:linear-gradient(180deg,#7c5cff,#6a4cf0);border-color:var(--violet);box-shadow:0 0 12px -4px #7c5cff}
.adjt input:checked::before{transform:translateX(16px);background:#fff}
.adjt input:active::before{width:18px}
.adjt input:checked:active::before{transform:translateX(12px)}
.adjtx{display:contents}
.rng{display:flex;align-items:baseline;justify-content:center;flex-wrap:wrap;gap:2px 12px;margin:-6px 0 12px;padding:0 4px;font-size:12px;text-align:center}
.rng b{color:var(--text)}
.rng .xwarn{flex-basis:100%;margin:2px 0 0}

/* panel na żywo */
#liveBox{margin:0 0 12px;font-size:13px}
.lv{display:flex;align-items:center;flex-wrap:wrap;gap:6px 14px;padding:8px 12px;border:1.5px solid var(--line);border-radius:var(--r-md)}
.lv.ok{border-color:var(--hit)}
.lv.bad{border-color:var(--miss)}
.lprog{flex:1 1 100%}
.lpt{margin-bottom:4px;font-size:13px}
.lpbar{height:10px;overflow:hidden;background:var(--line);border-radius:6px}
.lpbar i{display:block;height:100%;border-radius:6px}

/* średnia + wykres */
.panel{display:grid;grid-template-columns:110px 1fr;gap:10px}
.avg{display:grid;place-content:center;text-align:center;background:radial-gradient(circle at 50% 40%,#1fae741f,transparent 70%),#ffffff05}
.avg .num{font-size:58px;line-height:1;color:var(--hit);text-shadow:0 0 24px #1fae7455}

/* kafelki */
.tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:10px}
.tiles .box{text-align:center}
.tiles .num{display:block;margin-bottom:4px;font-size:34px;line-height:1}
.tiles small{font-size:11px;color:var(--mute)}

/* minuty i historia przeciw rywalowi */
.xbox{margin-top:10px}
.xh{margin-bottom:6px;font-size:14px;font-weight:700}
.xh .mute{font-size:12px;font-weight:500}
.xs{font-size:12px}
.mbars{display:flex;align-items:flex-end;gap:4px;height:96px}
.mb{
  position:relative; flex:1; height:100%;
  display:flex; flex-direction:column; justify-content:flex-end; align-items:center;
  font:700 11px var(--f-ui);
}
.mb span{margin-bottom:2px;color:var(--mute)}
.mb i{display:block;width:100%;opacity:.85;background:linear-gradient(180deg,var(--vio2),var(--violet));border-radius:4px 4px 0 0;transform-origin:bottom}
.mb small{max-width:100%;margin-top:3px;overflow:hidden;white-space:nowrap;font-size:9px;color:var(--mute)}
.vsum{margin-bottom:6px;font-size:13px}
.vsl{display:grid;gap:2px}
.vsr{display:grid;grid-template-columns:56px 64px 1fr auto;align-items:baseline;gap:8px;padding:5px 0;font-size:13px;border-top:1px solid var(--line)}
.vsr b{font:800 18px var(--f-num)}

/* ---------- 6. Sekcja drużyn (#p2) ---------- */
#p2 h2{margin:22px 0 8px;font-family:var(--f-ui);font-size:18px;font-weight:700;letter-spacing:-.015em;color:var(--text)}
/* nagłówek składu: „Przewidywany skład – ” spokojnie, nazwa drużyny pogrubiona */
#la,#lb{display:flex;align-items:baseline;flex-wrap:wrap;gap:0 6px}
#p2 #la,#p2 #lb{font-size:23px;line-height:1.2;letter-spacing:-.02em}
#p2 #la{margin-top:-4px}                    /* pierwszy nagłówek tuż pod górną krawędzią karty */
.lh-pre,.lh-team{font-weight:800;color:var(--text)}
.lh-chip{align-self:center;padding:2px 9px;font:700 12px var(--f-ui);letter-spacing:.01em;color:#fff;background:var(--violet-fill);border-radius:var(--r-pill);box-shadow:0 0 14px -4px var(--violet)}
#p2 .sugh{line-height:normal}

/* wybór drużyn */
#p2 .sels{display:grid;grid-template-columns:1fr 1fr;gap:10px}
#p2 .sels>div{position:relative}
#p2 .sels label{display:block;margin-bottom:4px;font-size:12px;color:var(--mute)}
#p2 .sels input,#p2 select{padding:10px 12px;font:600 16px var(--f-ui)}
#p2 option{background:var(--card);color:var(--text)}

/* nagłówek meczu: drużyna – VS z datą – rywal */
#p2 .head{
  position:relative; overflow:hidden; isolation:isolate;
  display:grid; grid-template-columns:1fr auto 1fr; align-items:start; justify-items:center; gap:8px;
  margin:18px 0 8px; padding:20px 12px 18px; text-align:center;
  border:1px solid var(--line); border-radius:var(--r-lg);
  background:
    radial-gradient(55% 75% at 0% 35%,color-mix(in srgb,var(--ca,#7c5cff) 34%,transparent),transparent 72%),
    radial-gradient(55% 75% at 100% 35%,color-mix(in srgb,var(--cb,#7c5cff) 34%,transparent),transparent 72%),
    linear-gradient(180deg,#14121c,#0c0c12);
}
/* linie parkietu: linia środkowa, koło środkowe i pola trzech sekund */
#p2 .head::before{
  content:""; position:absolute; inset:0; z-index:-1; pointer-events:none;
  background:
    linear-gradient(var(--court),var(--court)) 50% 0/1.5px 100% no-repeat,
    radial-gradient(circle at 50% 50%,transparent 62px,var(--court) 63px 64.5px,transparent 65.5px),
    radial-gradient(circle at 50% 50%,transparent 20px,var(--court) 21px 22.5px,transparent 23.5px);
}
#p2 .head::after{
  content:""; position:absolute; inset:-1px; z-index:-1; pointer-events:none;
  background:
    linear-gradient(90deg,var(--court) 1.5px,transparent 1.5px) 0 28%/22% 44% no-repeat,
    linear-gradient(270deg,var(--court) 1.5px,transparent 1.5px) 100% 28%/22% 44% no-repeat,
    linear-gradient(var(--court),var(--court)) 0 28%/22% 1.5px no-repeat,
    linear-gradient(var(--court),var(--court)) 0 72%/22% 1.5px no-repeat,
    linear-gradient(var(--court),var(--court)) 100% 28%/22% 1.5px no-repeat,
    linear-gradient(var(--court),var(--court)) 100% 72%/22% 1.5px no-repeat;
}
#p2 .head>.tcol{display:flex;flex-direction:column;align-items:center;width:100%;text-align:center}
#p2 .head .vsc{display:flex;flex-direction:column;align-items:center;align-self:start;gap:6px;padding-top:64px;text-align:center}
#p2 .vs{
  display:grid; place-items:center; width:52px; height:52px; border-radius:50%;
  font:800 22px var(--f-num); color:#fff; letter-spacing:.04em;
  background:#0c0c12; border:1.5px solid var(--court); box-shadow:0 0 0 6px #0c0c1280,0 0 30px -6px #7c5cff;
}
#p2 .gdate{font:600 12px var(--f-ui);line-height:1.35;white-space:nowrap;color:var(--text)}
#p2 .gdate b{display:block;margin-bottom:2px;font:800 24px var(--f-num);color:var(--text);font-variant-numeric:tabular-nums}
#p2 .logo{
  position:relative; overflow:hidden; display:grid; place-items:center;
  width:156px; height:156px; margin:0 auto 6px; border-radius:50%;
  background:var(--tc,var(--card2)); border:2px solid #ffffff1a; font:800 26px var(--f-num); color:#fff;
}
#p2 .logo img{position:absolute;inset:0;width:100%;height:100%;padding:2px;object-fit:contain;filter:drop-shadow(0 14px 22px #0009)}
/* gdy logo się wczyta: bez kolorowego koła, ramki i zapasowego skrótu */
#p2 .logo:has(img){background:transparent;border-color:transparent;border-radius:0;color:transparent;overflow:visible;isolation:isolate}
/* poświata w barwach drużyny za logo (bez tła koła logo „wisiało” w powietrzu, a cień ucinał się do kwadratu) */
#p2 .logo:has(img)::before{
  content:""; position:absolute; inset:-10% -18% -22%; z-index:-1; border-radius:50%; pointer-events:none;
  background:radial-gradient(closest-side,
    color-mix(in srgb,var(--tc) 75%,transparent) 0%,
    color-mix(in srgb,var(--tc) 40%,transparent) 45%,
    color-mix(in srgb,var(--tc) 12%,transparent) 72%,
    transparent 100%);
  filter:blur(6px);
}
#p2 .logo:has(img) img{filter:drop-shadow(0 0 18px color-mix(in srgb,var(--tc) 55%,transparent)) drop-shadow(0 12px 18px #0008)}
#p2 .tn{margin-top:8px;font:800 24px var(--f-num);line-height:1.05;text-shadow:0 2px 12px #000a}
#p2 .head .ring{margin:12px auto 10px}
#p2 .pill{font-size:18px}
#p2 .head .pill{display:inline-block}
#p2 .head .b2b,#p2 .head .restn{display:block;margin:8px auto 0;text-align:center}
.b2b{display:inline-block;margin-top:8px;padding:2px 10px;border-radius:var(--r-pill);background:var(--miss);color:#111;font:800 12px var(--f-ui)}
.restn{display:block;margin-top:8px;font-size:12px;color:var(--text)}

/* ostatnie H2H: jedna siatka – kreski i wyniki w równych kolumnach */
#p2 .h2h{display:grid;gap:8px}
#p2 .h2h .g3{display:grid;grid-template-columns:1fr auto auto auto 1fr;align-items:baseline;gap:10px}
#p2 .h2h .g3 .r,#p2 .h2h .g3 .hsc{display:contents}
#p2 .h2h .g3 .r>span.mute{text-align:center}
#p2 .h2h .num{font-size:22px}
#p2 .h2h .hsc>span{font-size:24px;white-space:nowrap;font-variant-numeric:tabular-nums}
#p2 .h2h .hsc>span:first-child{text-align:right}
#p2 .h2h .hsc>span:last-child{text-align:left}
#p2 .h2h .hsc>.hdash{text-align:center}
#p2 .h2h .avgl{margin-top:8px;text-align:center}
#p2 .w{color:var(--hit)}

/* wykresy punktów meczu i drużyny */
#p2 #sw,#p2 #sw1{margin:16px 0 18px}
#p2 .stat{gap:12px;margin:2px 0 12px;padding:10px 12px 10px 14px}
#p2 .chead{flex:1;min-width:0}
#p2 .trow{display:flex;align-items:flex-start;flex-wrap:nowrap;gap:10px}
#p2 .trow .pill{flex:0 0 auto;margin-top:2px;padding:1px 8px;font-size:16px;white-space:nowrap}
#p2 .stat .big{overflow:visible;white-space:normal;text-overflow:clip;font:700 20px/1.2 var(--f-ui);letter-spacing:-.015em}
#p2 .ring span{line-height:1}
#p2 .cavg{margin:8px 0 0;font-size:14px;font-weight:600;line-height:1.5;text-align:left;color:var(--text)}
#p2 .cavg b{color:var(--text)}
#p2 .bar{font-size:13px}
#p2 .ctrl{gap:8px;margin-top:12px}
#p2 .ctrl button{padding:7px 11px}
#p2 .line{min-width:58px}
.cmodes{margin-top:10px}

/* przewidywany skład */
#p2 .pl{display:grid;grid-template-columns:84px minmax(0,1fr) auto;align-items:center;gap:18px;padding:14px 6px;border-top:1px solid var(--line)}
#p2 .pl:first-child{border-top:0}
#p2 .pl[role="button"]{cursor:pointer;border-radius:10px}
#p2 .pl[role="button"]:hover{background:#ffffff06}
#p2 .pl b{display:block;margin-bottom:2px;font-size:19px}
#p2 .pl small{font-size:12px;color:var(--mute)}
#p2 .av{
  position:relative; overflow:hidden; display:grid; place-items:center;
  width:84px; height:84px; border-radius:50%; font:800 17px var(--f-num); color:#fff;
  box-shadow:0 0 0 2px var(--card),0 0 0 3.5px #ffffff1f,0 12px 24px -12px #000;
}
#p2 .av img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 12%}
.av .idot{position:absolute;top:2px;right:2px;z-index:2;width:14px;height:14px;border-radius:50%;background:var(--miss);border:2px solid var(--card)}
.av .idot.doubt{background:var(--orange)}
#p2 .tag{padding:1px 8px;text-align:center;color:var(--hit);border:1.5px solid var(--hit);border-radius:var(--r-sm);font:800 13px var(--f-num)}
#p2 .tag.start{color:var(--vio2);border-color:var(--vio2);background:var(--vsoft)}
#p2 .tag.maybe{color:var(--gold);border-color:var(--gold)}
#p2 .tag.inj{padding:3px 8px;line-height:1.1;color:var(--miss);border-color:var(--miss)}
#p2 .tag.inj small{display:block;margin-top:2px;font:600 11px var(--f-ui);color:var(--miss)}
#p2 .tag.inj.doubt,#p2 .tag.inj.doubt small{color:var(--orange);border-color:var(--orange)}
.outl{margin:0 4px 6px;font-size:12px;line-height:1.5;color:var(--mute)}
.outl b{font-weight:600;color:var(--text)}
/* boisko */
#p2 .court{
  position:relative; aspect-ratio:5/4; margin:0 0 12px; overflow:clip;
  border:1.5px solid var(--line2); border-radius:16px;
  background:
    radial-gradient(circle at 50% 100%,#7c5cff1c,transparent 70%),
    repeating-linear-gradient(90deg,#ffffff03 0 18px,transparent 18px 36px),
    #0d0d13;
}
#p2 .court::before{content:"";position:absolute;left:34%;right:34%;top:0;height:42%;border:1.5px solid var(--line);border-top:0}
#p2 .court::after{content:"";position:absolute;left:30%;right:30%;top:30%;height:26%;border:1.5px solid var(--line);border-radius:50%}
#p2 .tok{position:absolute;z-index:1;width:120px;transform:translate(-50%,-50%);text-align:center;cursor:pointer;border-radius:var(--r-md)}
#p2 .tok .av{width:88px;height:88px;margin:0 auto;font-size:22px}
#p2 .tok:hover .av{box-shadow:0 0 0 2px var(--card),0 0 0 4px var(--vio2),0 12px 24px -12px #000}
#p2 .tok:focus-visible{outline:2px solid var(--vio2);outline-offset:2px}
#p2 .tok span{display:block;margin-top:5px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;font:700 13px var(--f-ui);text-shadow:0 1px 6px #000}

/* porównanie drużyn: radar + pojedynki */
#cmpBox{--ca:var(--violet);--cb:var(--sky)}
.cmpgrid{display:grid;gap:6px;margin-top:8px}
.cmpradar{position:relative}
.radar{display:block;width:100%;max-width:360px;margin:0 auto;overflow:visible}
.radar .rg{fill:none;stroke:var(--line2);stroke-width:1}
.radar .rg-out{stroke:var(--line3);stroke-width:1.2}
.radar .rs{stroke:var(--line);stroke-width:1}
.radar .rl{font:700 11.5px var(--f-ui);fill:var(--mute)}
.radar .rp{stroke-width:2.2;stroke-linejoin:round}
.radar .rv{stroke:var(--card);stroke-width:1.6}
.cmphead{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:8px;margin-bottom:6px}
.cmphead .ch{display:flex;align-items:center;gap:8px;min-width:0;font:800 17px/1.1 var(--f-num);letter-spacing:.01em}
.cmphead .ch b{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cmphead .ch.b{justify-content:flex-end;text-align:right}
.cmphead .tlg{width:30px;height:30px;margin:0;flex:0 0 auto}
.cmphead .ch.a b{color:color-mix(in srgb,var(--ca) 45%,var(--text))}
.cmphead .ch.b b{color:color-mix(in srgb,var(--cb) 45%,var(--text))}
.cmphead .cvs{padding:2px 8px;font:700 12px var(--f-ui);color:var(--mute);border:1px solid var(--line2);border-radius:var(--r-pill)}
.duels{display:grid;gap:4px}
.duel{display:grid;grid-template-columns:54px minmax(0,1fr) 54px;align-items:center;gap:10px;padding:8px 10px;background:var(--card2);border:1px solid var(--line);border-radius:var(--r-md)}
.duel .dv{font:800 22px/1 var(--f-num);color:var(--mute);font-variant-numeric:tabular-nums}
.duel .dv.a{text-align:left}
.duel .dv.b{text-align:right}
.duel .dv.win{color:var(--text)}
.duel .dv.a.win{text-shadow:0 0 16px var(--ca)}
.duel .dv.b.win{text-shadow:0 0 16px var(--cb)}
.dbar{display:grid;grid-template-columns:1fr 1fr;gap:3px 2px}
.dlab{grid-column:1/-1;text-align:center;font:700 13px/1.2 var(--f-ui);color:var(--text)}
.dlab small{display:block;margin-top:1px;font:500 11px var(--f-ui);color:var(--mute)}
.dtrack{display:flex;justify-content:flex-end;height:8px;overflow:hidden;background:#ffffff0a;border-radius:4px 0 0 4px}
.dtrack.r{justify-content:flex-start;border-radius:0 4px 4px 0}
.dtrack i{display:block;height:100%;min-width:3px}
.dtrack .da{background:linear-gradient(270deg,var(--ca),color-mix(in srgb,var(--ca) 40%,transparent));border-radius:4px 0 0 4px}
.dtrack .db{background:linear-gradient(90deg,var(--cb),color-mix(in srgb,var(--cb) 40%,transparent));border-radius:0 4px 4px 0}

/* ---------- 7. Prawa kolumna ---------- */
/* Top 3: nagłówek drużyny w jej barwach, potem trzy rzędy miejsc */
.top3{width:100%;margin-top:10px;table-layout:fixed;border-collapse:separate;border-spacing:0;font-size:13px}
.top3 thead th{padding:4px 4px 8px;text-align:center;font:700 12px var(--f-ui);color:var(--mute)}
.top3 td{padding:4px 3px;text-align:center;vertical-align:top}
.top3 tr.tmh th{padding:14px 0 6px;text-align:left}
.top3 tbody tr.tmh:first-child th{padding-top:2px}
.tmh-in{
  display:flex; align-items:center; gap:10px; padding:7px 12px;
  font:800 17px/1.1 var(--f-num); letter-spacing:.01em; color:var(--text);
  background:linear-gradient(90deg,color-mix(in srgb,var(--tc) 34%,transparent),color-mix(in srgb,var(--tc) 6%,transparent) 70%,transparent);
  border-left:3px solid var(--tc); border-radius:var(--r-sm);
}
.tmh-in .tlg{width:26px;height:26px;margin:0}
.top3 .tpb{
  display:flex; flex-direction:column; align-items:center; justify-content:flex-start; gap:5px;
  width:100%; padding:8px 4px 7px; text-align:center; line-height:1.25;
  background:#ffffff03; border:1px solid transparent; border-radius:var(--r-md);
}
.top3 .tpb:hover{background:var(--vsoft);border-color:#7c5cff40}
.top3 tr.r1 .tpb{background:linear-gradient(180deg,color-mix(in srgb,var(--tc) 14%,transparent),transparent 80%);border-color:color-mix(in srgb,var(--tc) 30%,transparent)}
.top3 tr.r1 .tpb:hover{border-color:#7c5cff66}
.tpav{position:relative;display:inline-block;line-height:0}
.top3 .mav.tp{border:2px solid var(--tc);box-shadow:0 0 0 2px var(--card),0 6px 16px -6px color-mix(in srgb,var(--tc) 70%,#000)}
.tpav .rk{
  position:absolute; right:-4px; bottom:-2px; display:grid; place-items:center;
  width:20px; height:20px; font:800 12px/1 var(--f-num); font-style:normal; color:var(--text);
  background:var(--line2); border:2px solid var(--card); border-radius:50%;
}
.top3 tr.r1 .rk{color:#1a1300;background:linear-gradient(180deg,#ffd76a,#e6a817)}
.top3 tr.r2 .rk{color:#14141a;background:linear-gradient(180deg,#e9e9f0,#a9a9b6)}
.top3 tr.r3 .rk{color:#1a0d00;background:linear-gradient(180deg,#e7a46c,#a8622c)}
.top3 .tpb .tpname{display:flex;align-items:center;justify-content:center;min-height:2.6em;font-weight:600;overflow-wrap:anywhere}
.top3 .tpb .tpv{display:block;margin:0;font:800 21px/1 var(--f-num);color:var(--text)}
.top3 tr.r1 .tpb .tpv{color:var(--hit);text-shadow:0 0 14px #1fae7455}
.injnotes{display:grid;gap:6px;margin:12px 0 0;padding:10px 12px;list-style:none;font-size:13px;line-height:1.45;background:#ffffff04;border:1px solid var(--line);border-radius:var(--r-md)}
.injnotes .injw{margin:0 4px 0 0}
.injnotes b{font-weight:600}

/* kupon: każdy typ jako osobny „odcinek”, pod perforacją podsumowanie */
.legs{display:grid;gap:8px;margin:12px 0 0;padding:0;list-style:none}
.legempty{display:grid;gap:4px;padding:16px;text-align:center;font-size:13px;color:var(--mute);border:1px dashed var(--line2);border-radius:var(--r-md)}
.legempty b{font-size:15px;color:var(--text)}
.leg{
  --tc:var(--violet); --lc:var(--line3);
  position:relative; display:grid; grid-template-columns:auto 44px minmax(0,1fr) auto auto auto; align-items:center; gap:10px;
  padding:10px 10px 10px 12px; background:linear-gradient(90deg,color-mix(in srgb,var(--tc) 12%,var(--card2)),var(--card2) 45%);
  border:1px solid var(--line); border-radius:var(--r-md); overflow:hidden;
}
.leg::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--tc)}
.leg.hi{--lc:var(--hit)}
.leg.lo{--lc:var(--miss)}
.legno{font:800 14px var(--f-num);color:var(--mute);min-width:12px;text-align:center}
.legpic{display:grid;place-items:center;width:44px;height:44px}
.legpic .mav.lg{width:44px;height:44px;font-size:13px;border:2px solid var(--tc)}
.legpic .tlg{width:36px;height:36px;margin:0}
.leggame{display:grid;place-items:center;width:40px;height:40px;font:800 20px var(--f-num);color:var(--vio2);background:var(--vsoft);border-radius:50%}
.legtx{display:grid;gap:1px;min-width:0}
.legn{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;overflow-wrap:anywhere;font:700 15px/1.2 var(--f-ui)}
.legt{font:600 13px/1.25 var(--f-ui);color:var(--vio2)}
.legs2{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:12px}
.legp{display:grid;justify-items:center;min-width:54px}
.legp b{font:800 24px/1 var(--f-num);color:var(--lc);font-variant-numeric:tabular-nums}
.leg:not(.hi):not(.lo) .legp b{color:var(--text)}
.legp small{font:600 10.5px var(--f-ui);color:var(--mute)}
.tnow{display:block;font:600 10.5px var(--f-ui);color:var(--amber)}
.lego{display:grid;justify-items:center;gap:2px}
.lego small{font:600 10.5px var(--f-ui);color:var(--mute)}
.sodds{width:70px;padding:7px 8px;text-align:center;font:800 17px var(--f-num)}
.leg .x{width:30px;height:30px;padding:0;font-size:18px;line-height:1}

.slips{position:relative;display:grid;gap:10px;margin:18px 0 14px;padding-top:18px;border-top:2px dashed var(--line2)}
.slips:empty{display:none}
.slips::before,.slips::after{
  content:""; position:absolute; top:-12px; width:22px; height:22px; border-radius:50%;
  background:var(--bg); border:1px solid var(--line);
}
.slips::before{left:-34px}
.slips::after{right:-34px}
#slipCard{overflow:clip}              /* wycięcia kończą się na krawędzi karty */
.shero{
  display:grid; grid-template-columns:minmax(0,1.3fr) minmax(0,1fr); gap:10px; padding:14px;
  background:radial-gradient(120% 140% at 0% 0%,#1fae7426,transparent 60%),var(--card2);
  border:1px solid var(--line); border-radius:var(--r-lg);
}
.shw{display:grid;align-content:center;gap:2px}
.shw small,.shk small{font:600 12px var(--f-ui);color:var(--mute)}
.shw b{font:800 44px/1 var(--f-num);color:var(--hit);text-shadow:0 0 26px #1fae7466;font-variant-numeric:tabular-nums}
.shw>span{font:700 13px var(--f-ui)}
.shk{display:grid;gap:8px;padding-left:12px;border-left:1px solid var(--line)}
.shk>div{display:grid}
.shk b{font:800 26px/1.05 var(--f-num);font-variant-numeric:tabular-nums}
.shk span{font-size:11.5px}
.snote{padding:9px 12px;font-size:13px;color:var(--amber);background:#ffc2330f;border:1px solid #ffc23333;border-radius:var(--r-md)}
.srows{display:grid;gap:5px;padding:0 4px;font-size:14px}
.srows>div{display:flex;justify-content:space-between;gap:10px}
.srows>div>span:first-child{color:var(--mute)}
.smb{display:grid;gap:8px;padding:12px;background:#ffffff04;border:1px solid var(--line);border-radius:var(--r-md)}
.smr{display:grid;grid-template-columns:minmax(0,11em) minmax(40px,1fr) auto;align-items:center;gap:10px;font-size:13px}
.smr>span:first-child{color:var(--mute)}
.smr b{min-width:52px;text-align:right;font:800 18px var(--f-num)}
.smt{height:8px;background:#ffffff0a;border-radius:4px;overflow:hidden}
.smt i{display:block;height:100%;border-radius:4px}
.smt .m{background:linear-gradient(90deg,#5b3fd6,var(--vio2))}
.smt .k{background:linear-gradient(90deg,#4b4b5a,#9a9aa8)}
.sev{display:flex;justify-content:space-between;align-items:baseline;margin-top:2px;padding-top:8px;font-size:13px;border-top:1px solid var(--line)}
.sev span{color:var(--mute)}
.sev b{font:800 20px var(--f-num)}
.sev.pos b{color:var(--hit)}
.sev.neg b{color:var(--miss)}
.slips .xwarn{display:grid;gap:2px;margin:0;padding:9px 12px 9px 14px;font-size:12.5px;color:var(--text);background:#ff9f4312;border:1px solid #ff9f4340;border-left:3px solid var(--orange);border-radius:var(--r-md)}
.slips .xwarn b{color:var(--orange)}

/* kalkulator value */
/* przełącznik „bukmacher pokrywa podatek” */
.taxsw{position:relative;display:flex;align-items:center;gap:10px;margin:10px 0 2px;padding:9px 12px;font-size:13.5px;line-height:1.3;background:var(--card2);border:1px solid var(--line);border-radius:var(--r-md);cursor:pointer}
.taxsw input{position:absolute;opacity:0;width:1px;height:1px}
.taxsw small{display:block;font-size:12px}
.tsw{position:relative;flex:0 0 auto;width:38px;height:22px;background:var(--line2);border-radius:var(--r-pill)}
.tsw::after{content:"";position:absolute;top:3px;left:3px;width:16px;height:16px;background:#d6d6e0;border-radius:50%}
.taxsw input:checked+.tsw{background:var(--violet-fill)}
.taxsw input:checked+.tsw::after{left:19px;background:#fff}
.taxsw input:focus-visible+.tsw{outline:2px solid var(--vio2);outline-offset:2px}

.vlist{display:grid;gap:10px;margin:12px 0 14px}
.vempty{padding:10px 2px}
.vundo{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:8px 12px;font-size:13px;border:1px dashed var(--line2);border-radius:var(--r-md)}
.vundo .ld{padding:6px 12px;font-size:13px}
.vrow{padding:12px}
.vhead{display:flex;justify-content:space-between;align-items:flex-start;gap:10px}
.vhead b{display:block;font-size:17px}
.vhead small{font-size:12px}
.vmeta{display:flex;flex-wrap:wrap;gap:4px 14px;margin:6px 0 10px;font-size:13px}
.vmeta .vt{font-weight:700;color:var(--text)}
.vinp{display:flex;align-items:stretch;gap:8px}
.vinp label{flex:1;min-width:0}
.vodds{padding:9px 12px;font:700 16px var(--f-ui)}
.vres{display:flex;align-items:center;flex-wrap:wrap;gap:4px 14px;margin-top:10px;font-size:13px}
.vbadge{padding:3px 12px;color:var(--mute);border:1.5px solid var(--line);border-radius:var(--r-pill);font:800 14px var(--f-ui)}
.vbadge.vv-ok{color:var(--hit);border-color:var(--hit);background:#1fae7414}
.vbadge.vv-weak{color:var(--amber);border-color:var(--amber);background:#ffc23314}
.vbadge.vv-no{color:var(--miss);border-color:var(--miss);background:#e0484814}
.vmsg{margin-top:6px;font-size:12px;color:var(--mute)}
.vmsg:empty{display:none}
.vmsg.err{color:var(--orange)}

/* wspólne tło wierszy: kupon (stawka), kalkulator, mecze, starsze przyciski listy */
.sugb,.gm,.vrow{background:var(--card2);border:1px solid var(--line);border-radius:var(--r-lg)}
.sugb{display:flex;justify-content:space-between;align-items:center;gap:10px;width:100%;padding:10px 12px;text-align:left;cursor:pointer;color:var(--text);font:600 15px var(--f-ui)}
.sugb b{display:block;font-size:16px}
.sugb small{font-size:12px;color:var(--mute)}
.sugp{font:800 24px var(--f-num);color:var(--gold)}
.sugb:hover,.gm:hover{background:#18161f;border-color:#7c5cff80}

/* mecze dnia */
.dayseg{display:grid;grid-template-columns:1fr 1fr 1fr;gap:4px;margin:12px 0 10px;padding:4px;background:var(--card2);border:1px solid var(--line);border-radius:var(--r-lg)}
.dayseg button{padding:8px 6px;font-size:14px;background:transparent;border-color:transparent;border-radius:10px;color:#c9c9d6}
.dayseg button[aria-pressed="true"]{background:var(--violet-fill);border-color:var(--violet-fill);color:#fff;box-shadow:0 8px 18px -10px #7c5cff}
.ldate{margin:2px 0 4px;font-size:14px;font-weight:600;color:var(--text)}
.nl{display:grid;gap:8px;margin-top:12px}
.gm{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:10px;width:100%;padding:10px 12px;text-align:center;cursor:pointer;color:var(--text);font:600 15px var(--f-ui)}
.gm .tm{display:flex;flex-direction:column;align-items:center;gap:4px;min-width:0;padding:4px;cursor:pointer;border-radius:var(--r-md)}
.gm .tm:hover{background:var(--vsoft)}
.gm .sc{font:800 clamp(24px,2.2vw,32px) var(--f-num);white-space:nowrap;font-variant-numeric:tabular-nums;letter-spacing:.01em}
.gm.live{border-color:#e0484873;box-shadow:inset 0 0 0 1px #e0484826,0 0 24px -12px #e04848}
.livetag{display:inline-flex;align-items:center;gap:6px;color:#ff7a7a;font-weight:700}
.livetag i{width:8px;height:8px;border-radius:50%;background:var(--miss);box-shadow:0 0 0 0 #e0484899}
.gm .sc .w{color:var(--hit)}
.gm .st{grid-column:1/-1;margin-top:-4px;font-size:12px;color:var(--mute)}
.glogo{
  position:relative; overflow:hidden; display:grid; place-items:center; width:min(88px,100%); height:auto; aspect-ratio:1;
  background:var(--card); border:1px solid var(--line2); border-radius:50%; font:800 18px var(--f-num); color:var(--text);
}
.glogo img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
.glogo:has(img){background:transparent;border-color:transparent;border-radius:0;color:transparent}

/* ---------- 8. Stany ---------- */
/* szkielet ładowania */
.app.loading .card>*:not(.colb){visibility:hidden}
.app.loading .card::after{
  content:""; position:absolute; inset:20px; border-radius:var(--r-md); pointer-events:none;
  background:
    linear-gradient(var(--skel2) 0 0) 0 0/55% 26px no-repeat,
    linear-gradient(var(--skel3) 0 0) 0 46px/85% 14px no-repeat,
    linear-gradient(var(--skel3) 0 0) 0 72px/70% 14px no-repeat,
    linear-gradient(var(--skel3) 0 0) 0 106px/100% calc(100% - 106px) no-repeat;
}
.gm.skel{height:110px;cursor:default;background:linear-gradient(90deg,var(--skel1),var(--skel2),var(--skel1));background-size:200% 100%;border-color:var(--line)}
/* przycisk zwijania kart – widoczny tylko na telefonie */
.colb{display:none}

/* ---------- 9. Ruch (tylko gdy użytkownik nie wyłączył animacji) ---------- */
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes skel{from{opacity:.45}to{opacity:1}}
@keyframes skelw{from{background-position:200% 0}to{background-position:0 0}}
@keyframes shake{25%{transform:translateX(-4px)}75%{transform:translateX(4px)}}
@keyframes adjfade{from{opacity:.35}to{opacity:1}}
@keyframes livepulse{0%{box-shadow:0 0 0 0 #e0484899}70%{box-shadow:0 0 0 8px #e0484800}100%{box-shadow:0 0 0 0 #e0484800}}
@media (prefers-reduced-motion:no-preference){
  .tsw,.tsw::after{transition:background-color .2s,left .2s}
  .card{animation:rise .45s ease both}
  .app.loading .card{animation:none}
  .app.loading .card::after{animation:skel 1s ease-in-out infinite alternate}
  .gm.skel{animation:skelw 1.2s linear infinite}
  .bar i{transition:height .25s,background .25s;animation:grow .5s ease-out both}
  .mb i{animation:grow .5s ease-out both}
  .thr{transition:bottom .25s}
  .ring::before{transition:--p .9s ease}
  .lpbar i{transition:width .5s ease}
  .ld,.tabs button,.modes button:not(.addp),.ctrl button,.bnav button{transition:background .15s,border-color .15s,box-shadow .15s}
  .gm .tm{transition:background .15s}
  .adjt input{transition:background .25s,border-color .25s,box-shadow .25s}
  .adjt input::before{transition:transform .28s cubic-bezier(.34,1.56,.64,1),width .18s ease,background .2s}
  .adjtx.fade>*{animation:adjfade .3s ease both}
  .vodds.need{animation:shake .3s}
  .colb,.colb svg{transition:transform .2s}
  .livetag i{animation:livepulse 1.6s ease-out infinite}
  .tabs button,.dayseg button{transition:background .18s,color .18s,box-shadow .18s}
}

/* ---------- 10. Mniejsze ekrany ---------- */
@media (max-width:1000px){
  body{padding-bottom:76px}
  .app{width:100%;max-width:620px}
  .dash{grid-template-columns:1fr;max-width:620px}
  .bnav{
    display:flex; position:fixed; left:0; right:0; bottom:0; z-index:40; gap:6px;
    padding:8px 10px calc(8px + env(safe-area-inset-bottom,0px));
    background:#0c0c0fe6; border-top:1px solid var(--line); -webkit-backdrop-filter:blur(12px); backdrop-filter:blur(12px);
  }
  .bnav button{flex:1;padding:8px 4px;font-size:14px}
}

@media (max-width:640px){
  body{padding:8px 8px calc(84px + env(safe-area-inset-bottom,0px))}
  .app,.dash{width:100%;max-width:100%}
  .dash,.col{gap:12px}
  .top{top:6px;margin-bottom:12px;padding:8px 12px}
  .bico{width:34px;height:34px}
  .bico svg{width:20px;height:20px}
  .bico:has(.blogo){width:auto;height:40px}
  .bico:has(.blogo) .blogo{height:40px}
  .ttl{font-size:22px}
  #loadMsg{font-size:11px}
  .card{padding:16px}
  .card::before{left:18px;right:18px}
  .slips::before{left:-28px}
  .slips::after{right:-28px}
  .bnav{gap:4px;padding:6px 6px calc(6px + env(safe-area-inset-bottom,0px))}
  .bnav button{min-width:0;padding:10px 1px;font-size:12px}

  /* karta gracza */
  .who{align-items:flex-start;gap:12px}
  .who>div:last-child{flex:1;min-width:0}
  .avatar{--av:76px;--av-r:18px;font-size:20px}
  #pname{font-size:32px;overflow-wrap:anywhere}
  #psub,.pnext{font-size:12px}
  .tabs{gap:3px;margin-top:16px;padding:3px}
  .tabs button{padding:9px 2px;font-size:12px;letter-spacing:-.01em}
  .modes{display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px}
  .modes button:not(.addp),.addp{padding:9px 6px;font-size:14px}
  .stat{gap:8px;margin:14px 0 8px;padding:10px 10px 10px 12px}
  .stat .big{font-size:30px}
  .pill{font-size:16px}
  .ring{width:64px;height:64px}
  .ring::before{-webkit-mask:radial-gradient(circle,transparent 24px,#000 26px);mask:radial-gradient(circle,transparent 24px,#000 26px)}
  .ring span{font-size:20px}
  .panel{grid-template-columns:1fr;gap:8px}
  .avg{display:flex;align-items:baseline;justify-content:center;gap:10px;padding:8px}
  .avg .num{font-size:42px}
  .bars{gap:3px}
  .bar{font-size:12px}
  .lbl{gap:3px;font-size:9px}
  .lbl span{overflow:hidden;white-space:nowrap}
  .ctrl button{padding:10px 16px}
  .tiles{gap:6px}
  .tiles .box{padding:10px 6px}
  .tiles .num{font-size:24px}
  .tiles small{display:block;font-size:10px;line-height:1.2}
  .lv{padding:8px 10px;font-size:12px}
  .vsr{grid-template-columns:48px 56px 1fr auto;gap:6px}

  /* sekcja drużyn */
  #p2 h2{margin:18px 0 8px}
  #p2 #la,#p2 #lb{font-size:20px}
  #p2 #la{margin-top:-2px}
  #p2 .box{padding:10px}
  #p2 .lbl{gap:5px;font-size:10px}
  #p2 .sels{gap:8px}
  #p2 .sels input{padding:10px}
  #p2 .head{grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:4px;margin:14px 0 6px;padding:14px 6px 12px}
  #p2 .head::before{background:linear-gradient(var(--court),var(--court)) 50% 0/1.5px 100% no-repeat,radial-gradient(circle at 50% 50%,transparent 38px,var(--court) 39px 40.5px,transparent 41.5px)}
  #p2 .head .vsc{padding-top:8px}
  #p2 .vs{width:40px;height:40px;font-size:17px}
  #p2 .gdate{max-width:76px;font-size:10px;white-space:normal}
  #p2 .gdate b{font-size:18px}
  #p2 .logo{width:76px;height:76px;font-size:18px}
  #p2 .tn{margin-top:4px;font-size:17px}
  #p2 .head .ring{width:60px;height:60px;margin:8px auto 6px}
  #p2 .ring::before{-webkit-mask:radial-gradient(circle,transparent 23px,#000 25px);mask:radial-gradient(circle,transparent 23px,#000 25px)}
  #p2 .ring span{font-size:19px}
  #p2 .stat .ring{width:62px;height:62px}
  #p2 .head .b2b,#p2 .head .restn{font-size:11px}
  #p2 .h2h .g3{column-gap:6px}
  #p2 .h2h .num{font-size:18px;white-space:nowrap}
  #p2 .h2h .hsc>span{font-size:18px}
  #p2 .h2h .g3 .r>span.mute{font-size:11px}
  #p2 .trow{flex-wrap:wrap;gap:4px 8px}
  #p2 .trow .pill{font-size:14px}
  #p2 .cavg{font-size:12px}
  #p2 .bar{font-size:11px}
  #p2 .ctrl{gap:6px}
  #p2 .ctrl button{padding:9px 11px}
  #p2 .line{min-width:50px;font-size:20px}
  #p2 .pl{grid-template-columns:52px minmax(0,1fr) auto;gap:10px;padding:10px 2px}
  #p2 .av{width:52px;height:52px;font-size:14px}
  #p2 .pl b{font-size:16px}
  #p2 .pl small{font-size:11px}
  #p2 .tag{padding:1px 6px;font-size:12px}
  #p2 .tag.inj{padding:3px 8px}
  #p2 .tok{width:84px}
  #p2 .tok .av{width:68px;height:68px;font-size:16px}
  #p2 .tok span{font-size:11px}

  /* prawa kolumna */
  .top3{font-size:12px}
  .top3 td{padding:3px 1px}
  .top3 .tpb{padding:6px 2px;font-size:11.5px}
  .top3 .tpb .tpv{font-size:18px}
  .tmh-in{font-size:15px;padding:6px 10px}
  .mav.tp{width:42px;height:42px;font-size:12px}
  .tpav .rk{width:18px;height:18px;font-size:11px}
  .leg{grid-template-columns:36px minmax(0,1fr) auto auto;gap:8px;padding:9px 8px 9px 10px}
  .legno{display:none}
  .legpic,.legpic .mav.lg{width:36px;height:36px}
  .legpic .tlg{width:30px;height:30px}
  .leggame{width:34px;height:34px;font-size:17px}
  .legtx{grid-column:2/-1}
  .legp{grid-column:2;grid-row:2;justify-items:start;display:flex;align-items:baseline;gap:6px}
  .lego{grid-column:3;grid-row:2;display:flex;align-items:center;gap:6px}
  .leg .x{grid-column:4;grid-row:2}
  .legn{font-size:14px}
  .legp b{font-size:21px}
  .sodds{width:62px;padding:6px;font-size:16px}
  .shero{grid-template-columns:1fr;padding:12px}
  .shw b{font-size:40px}
  .shk{grid-template-columns:1fr 1fr;padding:10px 0 0;border-left:0;border-top:1px solid var(--line)}
  .smr{grid-template-columns:minmax(0,9em) minmax(30px,1fr) auto;gap:8px;font-size:12px}
  .duel{grid-template-columns:44px minmax(0,1fr) 44px;gap:6px;padding:7px 8px}
  .duel .dv{font-size:19px}
  .cmphead .ch{font-size:15px}
  .cmphead .tlg{width:24px;height:24px}
  .gm{gap:6px;padding:10px 8px}
  .gm .sc{font-size:26px}
  .glogo{width:min(66px,100%);font-size:15px}

  /* zwijane karty */
  .colb{
    display:grid; place-items:center; position:absolute; top:12px; right:12px; z-index:2;
    width:36px; height:36px; cursor:pointer; color:var(--text); background:var(--card2); border:1px solid var(--line2); border-radius:10px;
  }
  .card.collapsed .colb svg{transform:rotate(-90deg)}
  .card>h2:first-of-type{padding-right:44px;cursor:pointer}
  .card.collapsed{padding-top:16px;padding-bottom:16px}
  .card.collapsed>*:not(.colb):not(h2:first-of-type){display:none}
  .card.collapsed>h2:first-of-type,#p2 .card.collapsed>h2:first-of-type{margin:0}
}

@media (max-width:360px){
  .lego small{display:none}
  .leg{column-gap:6px}
  .tabs{grid-template-columns:repeat(4,minmax(0,1fr))}
  #pname{font-size:28px}
  #p2 .logo{width:62px;height:62px}
}
</style>
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🏀</text></svg>">
<script>/* dziennik błędów strony (czyta go debug.html) */
(function(){var N=window.NBA=window.NBA||{}; N.errors=[];
  function log(m){if(N.errors.length<50) N.errors.push(String(m))}
  N.logError=log;
  window.addEventListener('error',function(e){if(e&&e.message) log(e.message+' ('+(e.filename||'').split('/').pop()+':'+e.lineno+')')});
  window.addEventListener('unhandledrejection',function(e){log('Promise: '+((e.reason&&(e.reason.stack||e.reason.message))||e.reason))});
})();</script>
<script>(function(){var im=new Image();im.onload=function(){var l=document.querySelector('link[rel="icon"]');if(l){l.type='image/png';l.href='favicon.png'}};im.src='favicon.png'})();</script>
</head>
<body>
<main class="app loading">
<header class="top"><div class="brand"><span class="bico" aria-hidden="true"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="9.2"/><path d="M12 2.8v18.4M2.8 12h18.4"/><path d="M5.6 5.4c2.6 2.2 3.9 4.4 3.9 6.6s-1.3 4.4-3.9 6.6M18.4 5.4c-2.6 2.2-3.9 4.4-3.9 6.6s1.3 4.4 3.9 6.6"/></svg><img class="blogo" src="img/nba.png" alt="" onerror="this.remove()"></span><h1 class="ttl">NBA - Stats</h1></div><div class="load"><button type="button" class="ld" id="allBtn">Wczytaj wszystko (nba_data.json)</button><input type="file" id="allFile" accept=".json,application/json" class="sr" tabindex="-1"><button type="button" class="ld" id="loadBtn">Wczytaj players.json</button><input type="file" id="file" accept=".json,application/json" class="sr" tabindex="-1"><button type="button" class="ld" id="teamBtn">Wczytaj teams.json</button><input type="file" id="tfile" accept=".json,application/json" class="sr" tabindex="-1"><span class="mute" id="loadMsg"></span></div></header>
<div class="dash">
<div class="col">
<section class="card" id="cardPlayer" aria-label="Karta gracza">
  <div class="search">
    <label class="sr" for="q">Szukaj gracza</label>
    <input id="q" type="search" placeholder="Szukaj gracza, np. Jokić" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="sug">
    <ul id="sug" hidden></ul>
  </div>
  <div class="who">
    <div class="avatar" id="ini" aria-hidden="true">LD</div>
    <div><h1 id="pname">Luka Dončić</h1><div class="mute" id="psub">Los Angeles Lakers · Obrońca / Guard</div><div class="pnext" id="pnext"></div><div class="badges" id="pbadges"></div></div>
  </div>

  <div class="tabs" role="group" aria-label="Statystyka">
    <button data-k="pts" aria-pressed="false">Punkty</button>
    <button data-k="reb" aria-pressed="false">Zbiórki</button>
    <button data-k="ast" aria-pressed="false">Asysty</button>
    <button data-k="tpm" aria-pressed="true">Rzuty za 3</button>
    <button data-k="pr" aria-pressed="false">Pkt+Zb</button>
    <button data-k="pa" aria-pressed="false">Pkt+As</button>
    <button data-k="ra" aria-pressed="false">Zb+As</button>
    <button data-k="pra" aria-pressed="false">Pkt+Zb+As</button>
  </div>
  <div class="modes" role="group" aria-label="Kierunek i kupon">
    <button id="over" aria-pressed="true">Powyżej</button>
    <button id="under" aria-pressed="false">Poniżej</button>
    <button type="button" class="addp" id="addValue" title="Przenieś wybrany typ do kalkulatora value betów">+ Value</button>
  </div>

  <div class="stat">
    <span class="big" id="statName">Rzuty za 3</span>
    <span class="pill" id="pill">POWYŻEJ 4.5</span>
    <div class="ring" id="ring"><span id="chance">64%<small>szansa</small></span></div>
  </div>

  <div class="trend" id="trendBox"></div>
  <div class="adj" id="adjBox"></div>
  <div class="rng" id="rngBox" aria-live="polite"></div>
  <div id="liveBox"></div>
  <div class="panel">
    <div class="box avg"><div class="num" id="avg">5.5</div><div class="mute" id="avgLbl" style="font-size:12px">średnia, ostatnie 5</div></div>
    <div class="box">
      <div class="chart"><div class="bars" id="bars"><div class="thr" id="thr"></div></div><div class="lbl" id="lbl"></div></div>
    </div>
  </div>

  <div class="ctrl">
    <button id="minus" aria-label="Obniż linię">−1</button>
    <span class="line" id="lineVal">4.5</span>
    <button id="plus" aria-label="Podnieś linię">+1</button>
  </div>

  <div class="tiles">
    <div class="box"><span class="num" id="vsMil">4</span><small id="vsLbl">śr. vs MIL, ostatni mecz</small></div>
    <div class="box"><span class="num" id="hitrate">8/10</span><small>mecze powyżej linii</small></div>
    <div class="box"><span class="num" id="rankMil">2.</span><small id="rankLbl">MIL pod względem trójek traconych skrzydłowym</small></div>
  </div>
  <div class="box xbox" id="minBox" aria-label="Minuty w ostatnich meczach"></div>
  <div class="box xbox" id="vsBox" aria-label="Mecze przeciw najbliższemu rywalowi"></div>

</section>
<section class="card" id="topCard"><h2 class="sugh">Top 3 obu drużyn</h2><small class="mute">Średnie z ostatnich meczów w danych: punkty, zbiórki i asysty. <span class="injw">⚠︎</span> = kontuzja, <span class="injw doubt">⚠︎</span> = wątpliwy lub nie zagrał w ostatnim meczu (przyczyny pod tabelą). Kliknij gracza, żeby otworzyć jego kartę na tej statystyce.</small><div id="topBox" style="overflow-x:auto"></div></section>
<section class="card" id="slipCard"><h2 class="sugh">Mój kupon</h2>
<ol id="slBody" class="legs" aria-label="Typy na kuponie"></ol>
<div id="slSum" class="slips"></div><button type="button" class="ld" id="slClear">Wyczyść kupon</button></section>
<section class="card" id="valueCard"><h2 class="sugh">Kalkulator value betów</h2><small class="mute">Kliknij „+ Value” na karcie gracza, a typ trafi tu z szansą z modelu. Wpisz kurs bukmachera: „Value ✓” gdy przewaga (EV) po podatku wynosi co najmniej 1% i nie spada poniżej −4% przy ostrożnej szansie (lekko obniżonej z powodu niepewności), a gracz ma co najmniej 6 meczów; „Słabe value” gdy EV jest dodatnie, ale niepewne; „Na granicy” od −3% do 0; „Brak value” poniżej. Typ z kursem dodasz do kuponu przyciskiem „+ Kupon”.</small>
<label class="taxsw"><input type="checkbox" id="noTax"><span class="tsw" aria-hidden="true"></span><span>Bukmacher pokrywa podatek za mnie <small class="mute">(gra bez podatku – liczymy bez 12%)</small></span></label>
<div id="vlList" class="vlist"></div><button type="button" class="ld" id="vlClear">Wyczyść kalkulator</button></section>





</div>
<div id="p2">
<div class="col"><section class="card" id="cardTeams" aria-label="Mecz drużyn"><div class="load2"><button type="button" class="ld" id="tdBtn">Wczytaj teams_detail.json</button><input type="file" id="tdFile" accept=".json,application/json" class="sr" tabindex="-1"><span class="mute" id="tdMsg"></span></div>
  <div class="sels">
    <div><label for="qa">Drużyna</label><input id="qa" type="search" placeholder="Szukaj drużyny, np. Nuggets" autocomplete="off"><ul class="sg" id="ga" hidden></ul><select id="ta" hidden></select></div>
    <div><label for="qb">Rywal</label><input id="qb" type="search" placeholder="Szukaj rywala, np. Pelicans" autocomplete="off"><ul class="sg" id="gb" hidden></ul><select id="tb" hidden></select></div>
  </div>
  <div class="head" id="head"></div>
  <h2>Ostatnie H2H</h2>
  <div class="box h2h" id="h2h"></div>

  <h2>Punkty całego meczu</h2>
  <div class="ctrl" id="sw1" role="group" aria-label="Mecze której drużyny"></div>
  <div id="c1"></div>

  <h2 id="h2team">Punkty drużyny</h2>
  <div class="ctrl" id="sw" role="group" aria-label="Wybierz drużynę"></div>
  <div id="c2"></div>

  </section>
<section class="card" id="cmpCard"><h2 class="sugh">Porównanie drużyn</h2><small class="mute">Radar: atak i obrona jako miejsce wśród drużyn w danych, forma z ostatnich meczów, winrate sezonu i odpoczynek.</small><div id="cmpBox"></div></section>
</div>
<div class="col"><section class="card" id="cardLineups">
  <h2 id="la">Przewidywany skład</h2>
  <div class="box" id="lineA"></div>
  <h2 id="lb">Przewidywany skład</h2>
  <div class="box" id="lineB"></div>
</section>
<section class="card" id="liveCard"><h2 class="sugh" id="liveTitle">Dzisiejsze mecze</h2>
<div class="dayseg" role="group" aria-label="Który dzień meczowy pokazać"><button type="button" data-day="-1" aria-pressed="false">‹ Poprzedni</button><button type="button" data-day="0" aria-pressed="true">Dziś</button><button type="button" data-day="1" aria-pressed="false">Następny ›</button></div>
<div class="ldate" id="liveDate"></div>
<small class="mute" id="liveNote">Kliknij drużynę, żeby otworzyć ją po lewej stronie razem z rywalem.</small><div class="nl" id="liveList"><div class="gm skel"></div><div class="gm skel"></div><div class="gm skel"></div></div></section>
</div>
</div>
</div>

</main>

<script id="nba-core">
/* ===== NBA - Stats: rdzeń obliczeń (czyste funkcje, bez DOM – testowane w tests/test_core.js) ===== */
(function(root){
  'use strict';
  var C={};
  /* Wszystkie „magiczne liczby” w jednym miejscu, z opisem. */
  C.CFG={
    MIN_GAMES_VALUE:6,    // poniżej tylu meczów nie dajemy oceny „Value ✓” (za mała próba)
    VALUE_EV:0.01,        // „Value ✓”: EV po podatku ≥ 1% przy szansie z modelu…
    VALUE_EV_LO:-0.04,    // …i nie gorsze niż −4% przy ostrożnej szansie
    EDGE_EV:-0.03,        // od −3% do 0: „Na granicy” (blisko opłacalności, zależy od kursu)
    CAUTION:0.25,         // ostrożna szansa = szansa − 25% drogi do dolnej granicy zakresu
                          // (pełna dolna granica przy 10 meczach to ok. −13 pkt proc. – zbyt surowo)
    ODDS_MIN:1.01, ODDS_MAX:50,   // akceptowany zakres kursu dziesiętnego
    ADJ_SHRINK:0.5,       // korekta za rywala: bierzemy połowę różnicy względem ligi (dane DVP są rozchwiane)
    ADJ_CAP:0.15,         // …i najwyżej ±15%
    TAX_RATE:0.12,        // podatek od stawki (PL)
    TAX:0.12,             // podatek liczony teraz: 0, gdy bukmacher pokrywa podatek za gracza (przełącznik w kalkulatorze)
    BIG_WIN:2280, BIG_TAX:0.10,   // 10% od całej wygranej powyżej 2280 zł
    STAKE:10,             // stała stawka kuponu
    WIN_SD_MIN:11, WIN_SD_MAX:16, // odchylenie różnicy punktów w meczu NBA (szansa na wygraną)
    WIN_P_MIN:0.03, WIN_P_MAX:0.97, // szansa na wygraną nigdy nie jest pewnością
    FETCH_TIMEOUT:10000   // ms – limit czasu zapytań do ESPN
  };
  C.mean=function(v){if(!v||!v.length) return 0; var s=0; for(var i=0;i<v.length;i++) s+=v[i]; return s/v.length};
  /* wariancja z próby (n−1) – przy 10 meczach to ma znaczenie */
  C.varS=function(v){var n=v?v.length:0; if(n<2) return 0; var m=C.mean(v),s=0; for(var i=0;i<n;i++) s+=(v[i]-m)*(v[i]-m); return s/(n-1)};
  /* P(X ≤ k) dla Poissona */
  C.poisCdf=function(k,m){if(k<0) return 0; if(m<=0) return 1; var p=Math.exp(-m),s=p; for(var i=1;i<=k;i++){p*=m/i; s+=p} return Math.min(1,s)};
  /* P(X ≤ k) dla ujemnego dwumianowego o średniej m i wariancji v (v > m) */
  C.nbCdf=function(k,m,v){
    if(k<0) return 0; if(m<=0) return 1;
    if(!(v>m*1.0001)) return C.poisCdf(k,m);
    var r=m*m/(v-m), q=r/(r+m), p=Math.exp(r*Math.log(q)), s=p;
    for(var i=1;i<=k;i++){p*=(i-1+r)/i*(1-q); s+=p}
    return Math.min(1,s);
  };
  /* Model statystyki gracza (liczby całkowite: pkt, zb., as., trójki i ich sumy):
     ujemny dwumianowy, bo rozrzut wyników NBA jest wyraźnie większy niż w Poissonie.
     factor = korekta za rywala (skaluje średnią i odchylenie). Zwraca szansę na „powyżej” i jej zakres
     przy średniej ± 1 błąd standardowy (to, jak bardzo 10 meczów może się mylić). */
  C.countModel=function(vals,line,factor){
    var n=vals?vals.length:0; if(!n) return null;
    var f=factor||1, m=C.mean(vals)*f, v=Math.max(C.varS(vals)*f*f,m), k=Math.floor(line);
    var over=function(mm){var vv=v*(mm/Math.max(m,1e-9)); return 1-C.nbCdf(k,Math.max(mm,0),Math.max(vv,mm))};
    var se=n>1?Math.sqrt(v/n):m;
    return {pOver:over(m),lo:over(Math.max(m-se,0)),hi:over(m+se),m:m,sd:Math.sqrt(v),n:n};
  };
  /* rozkład normalny – sumy punktów drużyn (duże liczby) */
  C.ncdf=function(z){var t=1/(1+0.2316419*Math.abs(z)),d=0.3989423*Math.exp(-z*z/2),p=d*t*(0.3193815+t*(-0.3565638+t*(1.781478+t*(-1.821256+t*1.330274))));return z>0?1-p:p};
  C.normalModel=function(vals,line){
    var n=vals?vals.length:0; if(!n) return null;
    var m=C.mean(vals), sd=Math.max(Math.sqrt(C.varS(vals)),6), se=sd/Math.sqrt(n);
    var over=function(mm){return 1-C.ncdf((line-mm)/sd)};
    return {pOver:over(m),lo:over(m-se),hi:over(m+se),m:m,sd:sd,n:n};
  };
  /* Kurs dziesiętny: „1,85”, „1.85”, „ 2.10 ”. Odrzuca „2 10”, „-110”, „1.8.5”, tekst i kursy spoza zakresu. */
  C.parseOdds=function(v){
    var t=String(v==null?'':v).trim().replace(',','.');
    if(!/^\d{1,3}(\.\d{1,3})?$/.test(t)) return null;
    var n=parseFloat(t); return (n>=C.CFG.ODDS_MIN&&n<=C.CFG.ODDS_MAX)?n:null;
  };
  C.oddsHint=function(v){var t=String(v==null?'':v).trim(); if(!t) return ''; return C.parseOdds(t)?'':'Kurs dziesiętny '+String(C.CFG.ODDS_MIN).replace('.',',')+'–'+C.CFG.ODDS_MAX+', np. 1,85'};
  /* Ocena value z niepewnością, PO PODATKU: „Value ✓” tylko gdy nawet pesymistyczna szansa daje EV ≥ 5% i próba jest wystarczająca. */
  C.verdict=function(p,lo,odds,n){
    if(p==null||!odds) return {cls:'',txt:'Wpisz kurs',ev:null,evLo:null};
    var k=odds*(1-C.CFG.TAX);   // w Polsce 12% stawki idzie na podatek (o ile nie pokrywa go bukmacher), więc realny kurs jest niższy
    var pc=lo==null?p:p-C.CFG.CAUTION*Math.max(0,p-lo);   // ostrożna szansa: lekko w dół, nie do samej dolnej granicy
    var ev=p/100*k-1, evLo=pc/100*k-1;
    if(n!=null&&n<C.CFG.MIN_GAMES_VALUE) return {cls:'vv-weak',txt:'Za mało meczów ('+n+')',ev:ev,evLo:evLo};
    if(ev>=C.CFG.VALUE_EV&&evLo>=C.CFG.VALUE_EV_LO) return {cls:'vv-ok',txt:'Value ✓',ev:ev,evLo:evLo};
    if(ev>=0) return {cls:'vv-weak',txt:'Słabe value',ev:ev,evLo:evLo};
    if(ev>=C.CFG.EDGE_EV) return {cls:'vv-weak',txt:'Na granicy',ev:ev,evLo:evLo};
    return {cls:'vv-no',txt:'Brak value',ev:ev,evLo:evLo};
  };
  /* Wypłata kuponu z polskim podatkiem */
  C.payout=function(stake,odds){
    var net=stake*(1-C.CFG.TAX), gross=net*odds, big=gross>C.CFG.BIG_WIN, win=big?gross*(1-C.CFG.BIG_TAX):gross;
    return {net:net,gross:gross,big:big,bigTax:big?gross*C.CFG.BIG_TAX:0,win:win,profit:win-stake,profitPct:(win-stake)/stake};
  };
  /* Data w czasie wschodnim USA (z czasem letnim) */
  C.etDate=function(ts){
    var d=ts instanceof Date?ts:new Date(ts); if(isNaN(d)) return String(ts||'').slice(0,10);
    try{return new Intl.DateTimeFormat('en-CA',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit'}).format(d)}
    catch(e){
      var y=d.getUTCFullYear(), sun=function(mo,nth){var x=new Date(Date.UTC(y,mo,1)); x.setUTCDate(1+(7-x.getUTCDay())%7+7*(nth-1)); return x.getTime()};
      var off=(d.getTime()>=sun(2,2)+7*36e5&&d.getTime()<sun(10,1)+6*36e5)?-4:-5;
      return new Date(d.getTime()+off*36e5).toISOString().slice(0,10);
    }
  };
  /* Czas do końca kwarty z ESPN: „5:21” albo w ostatniej minucie same sekundy „34.5” */
  C.clockLeftMin=function(c){
    var t=String(c==null?'':c).trim(); if(!t) return 0;
    if(t.indexOf(':')>-1){var a=t.split(':'); return (+a[0]||0)+(+a[1]||0)/60}
    var s=parseFloat(t); return isNaN(s)?0:s/60;
  };
  /* Minuty meczu, które już upłynęły (4×12 + dogrywki po 5) i pełna długość meczu */
  C.gameMinutes=function(period,clock){
    var per=+period||0, left=C.clockLeftMin(clock);
    var elapsed=per<=0?0:per<=4?(per-1)*12+(12-left):48+(per-5)*5+(5-left);
    var total=per>4?48+(per-4)*5:48;
    return {elapsed:Math.max(0,elapsed),total:total};
  };
  /* Escapowanie tekstu do HTML (także do atrybutów) */
  C.esc=function(t){return String(t==null?'':t).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;')};
  root.NBA=root.NBA||{}; root.NBA.core=C;
})(typeof window!=='undefined'?window:this);
</script>
<script>
(function(){
  'use strict';
  var NBA=window.NBA=window.NBA||{};
  var K={pts:["Punkty","punktów"],reb:["Zbiórki","zbiórek"],ast:["Asysty","asyst"],tpm:["Rzuty za 3","trójek"],pr:["Punkty + zbiórki","pkt+zb."],pa:["Punkty + asysty","pkt+as."],pra:["Punkty + zbiórki + asysty","pkt+zb.+as."],ra:["Zbiórki + asysty","zb.+as."]};
  var COMBO={pr:['pts','reb'],pa:['pts','ast'],pra:['pts','reb','ast'],ra:['reb','ast']};
  function comboOf(p,k){
    var parts=COMBO[k]; if(!parts) return null;
    var arrs=parts.map(function(x){return p.s[x]&&p.s[x][2]}); if(arrs.some(function(a){return !a})) return null;
    var n=Math.min.apply(null,arrs.map(function(a){return a.length})), v=[];
    for(var i=0;i<n;i++){v.push(arrs.reduce(function(s,a){return s+a[a.length-n+i]},0))}
    var m=v.reduce(function(x,y){return x+y},0)/n;
    return [Math.floor(m)+0.5, Math.ceil(Math.max.apply(null,v)*1.15), v];
  }
  var P=[
   {n:"Luka Dončić",ini:"LD",team:"LAL",pos:"rozgrywający",opp:"MIL",time:"20:00 ET",home:false,real:"nba.com + statmuse.com, stan na 11.11.2026",rec:[10,2],
    o:["GSW","LAC","@UTA","POR","@GSW","TOR","MIA","@SAC","POR","@ATL"],
    
    s:{pts:[38.5,60,[28,23,52,41,37,45,42,40,53,32]],reb:[7.5,16,[8,6,8,5,7,15,7,9,5,8]],ast:[7.5,14,[7,7,10,9,5,6,13,7,5,10]],tpm:[4.5,10,[5,2,8,6,6,8,6,6,5,3]]}},
   {n:"Nikola Jokić",ini:"NJ",team:"DEN",pos:"środkowy",opp:"MEM",time:"20:00 ET",home:false,rec:[5,4],
    o:["UTA","SAS","LAL","MIN","OKC","HOU","POR","DAL","MEM","SAC"],
    s:{pts:[28.5,40,[28,31,24,35,29,27,33,26,30,32]],reb:[12.5,18,[12,14,11,15,13,12,16,10,13,14]],ast:[10.5,15,[10,9,12,11,8,13,10,9,11,12]],tpm:[1.5,5,[1,2,0,1,3,1,2,0,1,1]]}},
   {n:"Stephen Curry",ini:"SC",team:"GSW",pos:"rozgrywający",opp:null,time:"",home:true,rec:[8,3],
    o:["LAC","SAC","POR","MEM","PHX","UTA","DEN","LAL","HOU","SAS"],
    s:{pts:[28.5,40,[29,34,22,31,27,38,25,30,33,28]],reb:[4.5,8,[4,5,3,6,4,5,4,3,5,4]],ast:[6.5,10,[6,8,5,7,9,6,5,7,8,6]],tpm:[4.5,10,[5,7,3,6,4,9,4,5,6,4]]}},
   {n:"Jayson Tatum",ini:"JT",team:"BOS",pos:"skrzydłowy",opp:"TOR",time:"19:00 ET",home:false,rec:[9,2],
    o:["MIA","ORL","CLE","ATL","CHA","TOR","PHI","DET","IND","BKN"],
    s:{pts:[29.5,40,[31,27,35,24,29,33,26,30,28,36]],reb:[8.5,14,[8,10,7,9,6,11,8,9,7,10]],ast:[4.5,10,[5,4,6,7,3,5,6,4,5,8]],tpm:[3.5,8,[4,3,5,2,3,6,3,4,2,5]]}},
   {n:"Victor Wembanyama",ini:"VW",team:"SAS",pos:"środkowy",opp:null,time:"",home:false,rec:[9,2],
    o:["DEN","OKC","LAL","MIN","PHX","DAL","MEM","UTA","GSW","POR"],
    s:{pts:[28.5,40,[27,31,24,35,29,22,33,28,30,26]],reb:[12.5,18,[12,14,10,16,11,13,15,12,10,14]],ast:[3.5,8,[3,4,2,5,3,4,2,3,4,3]],tpm:[2.5,6,[2,3,1,4,2,1,3,2,3,2]]}}
  ];
  var TEAM_NAMES={ATL:"Atlanta Hawks",BOS:"Boston Celtics",BKN:"Brooklyn Nets",CHA:"Charlotte Hornets",CHI:"Chicago Bulls",CLE:"Cleveland Cavaliers",DAL:"Dallas Mavericks",DEN:"Denver Nuggets",DET:"Detroit Pistons",GSW:"Golden State Warriors",HOU:"Houston Rockets",IND:"Indiana Pacers",LAC:"LA Clippers",LAL:"Los Angeles Lakers",MEM:"Memphis Grizzlies",MIA:"Miami Heat",MIL:"Milwaukee Bucks",MIN:"Minnesota Timberwolves",NOP:"New Orleans Pelicans",NYK:"New York Knicks",OKC:"Oklahoma City Thunder",ORL:"Orlando Magic",PHI:"Philadelphia 76ers",PHX:"Phoenix Suns",POR:"Portland Trail Blazers",SAC:"Sacramento Kings",SAS:"San Antonio Spurs",TOR:"Toronto Raptors",UTA:"Utah Jazz",WAS:"Washington Wizards"};
  /* [kolor główny, kolor zapasowy] – czytelne na ciemnym i jasnym tle */
  var TEAM_COLORS={ATL:["#E03A3E","#C1D32F"],BOS:["#007A33","#BA9653"],BKN:["#5a5a5a","#c8c8c8"],CHA:["#00788C","#5b3fa8"],CHI:["#CE1141","#9a9a9a"],CLE:["#860038","#FDBB30"],DAL:["#00538C","#B8C4CA"],DEN:["#2a5ea8","#FEC524"],DET:["#C8102E","#1D42BA"],GSW:["#1D428A","#FFC72C"],HOU:["#CE1141","#C4CED4"],IND:["#1e4a8c","#FDBB30"],LAC:["#C8102E","#1D428A"],LAL:["#552583","#FDB927"],MEM:["#5D76A9","#F5B112"],MIA:["#98002E","#F9A01B"],MIL:["#00471B","#EEE1C6"],MIN:["#236192","#78BE20"],NOP:["#23406e","#B4975A"],NYK:["#006BB6","#F58426"],OKC:["#007AC1","#EF3B24"],ORL:["#0077C0","#C4CED4"],PHI:["#006BB6","#ED174C"],PHX:["#E56020","#5b3fa8"],POR:["#E03A3E","#a0a0a0"],SAC:["#5A2D81","#8a9aa2"],SAS:["#8a8d8f","#00b2a9"],TOR:["#CE1141","#A1A1A4"],UTA:["#753bbd","#F9A01B"],WAS:["#E31837","#2a4f86"]};
  var POS_NAMES={G:"Obrońca / Guard",F:"Skrzydłowy / Forward",C:"Środkowy / Center",PG:"Rozgrywający / Point Guard",SG:"Rzucający obrońca / Shooting Guard",SF:"Niski skrzydłowy / Small Forward",PF:"Silny skrzydłowy / Power Forward"};
  function teamName(k){var t=NBA.p2&&NBA.p2.team?NBA.p2.team(k):null; return (t&&t.n)||TEAM_NAMES[k]||k||''}
  function posName(p){if(!p) return ''; var x=String(p).toUpperCase(); return POS_NAMES[x]||(String(p).charAt(0).toUpperCase()+String(p).slice(1))}
  /* dzień + godzina AM/PM w strefie przeglądarki */
  function fmtWhen(ts){
    var d=ts?new Date(ts):null; if(!d||isNaN(d)) return null;
    var day='', tm='';
    try{day=d.toLocaleDateString('pl-PL',{weekday:'long',day:'2-digit',month:'2-digit'})}catch(e){day=d.toISOString().slice(0,10)}
    try{tm=d.toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit',hour12:true})}catch(e){tm=''}
    return {day:day,time:tm};
  }
  NBA.names=TEAM_NAMES; NBA.colors=TEAM_COLORS; NBA.teamName=teamName; NBA.fmtWhen=fmtWhen;
  NBA.P=P; var LIVE={games:[],box:{}}; var DVP=null; try{DVP=JSON.parse(localStorage.getItem("dvp"))}catch(e){}
  var DVPX=null; try{DVPX=JSON.parse(localStorage.getItem("dvpx"))}catch(e){}
  var ADJ_ON=true; try{ADJ_ON=localStorage.getItem('adjOn')!=='0'}catch(e){}
  try{NBA.INJ=JSON.parse(localStorage.getItem("inj"))}catch(e){}
  try{NBA.INJID=JSON.parse(localStorage.getItem("injid"))}catch(e){}
  /* kontuzja gracza: po id (pewne), a gdy brak – po znormalizowanym nazwisku */
  NBA.injFor=function(name,id){
    if(id&&NBA.INJID&&NBA.INJID[String(id)]) return NBA.INJID[String(id)];
    var k=String(name||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z ]/g,'').trim();
    return (NBA.INJ&&NBA.INJ[k])||null;
  };
  var pl=P[0], key="pts", vals=[], line=4.5, over=true, MAX=8, avg=0;
  var $=function(id){return document.getElementById(id)};
  var bars=$('bars'), lbl=$('lbl'), els=[], lbls=[];
  for(var i=0;i<10;i++){
    var b=document.createElement('div'); b.className='bar'; b.innerHTML='<span></span><i></i>';
    bars.insertBefore(b,$('thr')); els.push(b);
    var l=document.createElement('span'); lbl.appendChild(l); lbls.push(l);
  }
  /* ===== model szansy z korektą za rywala ===== */
  var LGI={pts:2,reb:3,ast:4,tpm:5};
  function posGrp(p){var x=String(p&&p.pos||''); if(/^[GFC]$/i.test(x)) return x.toUpperCase(); var n=nrmN(x); return /srodk|center/.test(n)?'C':/skrzyd|forward/.test(n)?'F':'G'}
  function nextOppOf(p){var raw=(NBA.p2&&NBA.p2.nextRaw)?NBA.p2.nextRaw(p.team):null; return (raw&&raw.opp)||p.opp||null}
  function oppFactor(p,k){
    var opp=nextOppOf(p); if(!opp) return null;
    var g=posGrp(p), parts=COMBO[k]||[k], fs=[], ws=[], rks=[];
    for(var i=0;i<parts.length;i++){
      var x=parts[i], rx=DVPX&&DVPX[opp]&&DVPX[opp][g]?DVPX[opp][g][x]:null, rk=DVP&&DVP[opp]&&DVP[opp][g]?DVP[opp][g][x]:null, f=null;
      var CF=NBA.core.CFG;
      if(rx) f=1+CF.ADJ_SHRINK*(rx-1); else if(rk) f=1+0.08*(15.5-rk)/14.5;   // bez dvpx: z samego miejsca 1–30, najwyżej ±8%
      if(f===null) return null;
      var v=p.s&&p.s[x]&&p.s[x][2]; fs.push(f); ws.push(v&&v.length?Math.max(mn(v),0.5):1); if(rk) rks.push(rk);
    }
    var sw=ws.reduce(function(a,b){return a+b},0), f=fs.reduce(function(a,b,i){return a+b*ws[i]},0)/sw;
    f=Math.max(1-NBA.core.CFG.ADJ_CAP,Math.min(1+NBA.core.CFG.ADJ_CAP,f));
    return {f:f,opp:opp,g:g,rank:rks.length?Math.round(rks.reduce(function(a,b){return a+b},0)/rks.length):null};
  }
  /* jeden model dla wszystkich statystyk gracza (także sum): ujemny dwumianowy z NBA.core,
     z zakresem niepewności (średnia ± błąd standardowy) */
  function modelP(p,k,ln,ov){
    var d=p&&p.s&&(p.s[k]||comboOf(p,k)); if(!d||!d[2]||!d[2].length) return null;
    var v=d[2], adj=ADJ_ON?oppFactor(p,k):null, cm=NBA.core.countModel(v,ln,adj?adj.f:1); if(!cm) return null;
    var pr=function(x){return Math.round(x*100)};
    return {p:pr(ov?cm.pOver:1-cm.pOver), lo:pr(ov?cm.lo:1-cm.hi), hi:pr(ov?cm.hi:1-cm.lo), m:mn(v), mm:cm.m, adj:adj, n:cm.n};
  }
  function renderAdj(mp){
    var el=$('adjBox'); if(!el) return;
    /* przełącznik tworzony raz – dzięki temu jego animacja się nie przerywa */
    if(!$('adjChk')) el.innerHTML='<label class="adjt"><input type="checkbox" role="switch" id="adjChk"'+(ADJ_ON?' checked':'')+'> Uwzględnij rywala</label><span class="adjtx" id="adjTxt"></span>';
    var cb=$('adjChk'); if(cb.checked!==ADJ_ON) cb.checked=ADJ_ON;
    var a=mp&&mp.adj, txt;
    if(!ADJ_ON) txt='<span class="mute">Szansa liczona z samej średniej ostatnich meczów.</span>';
    else if(!a) txt='<span class="mute">Brak danych o obronie najbliższego rywala – szansa z samej średniej.</span>';
    else{
      var pc=Math.round((a.f-1)*100), lab=pc>=3?'<b class="pos">łatwy rywal</b>':pc<=-3?'<b class="neg">trudny rywal</b>':'<b>przeciętny rywal</b>';
      txt='<span>'+escH(teamName(a.opp))+(a.rank?' ('+a.rank+'. miejsce w traconych '+escH(K[key][1])+', poz. '+a.g+')':'')+' · '+lab+'</span><span class="mute">średnia '+mp.m.toFixed(1)+' → <b style="color:var(--text)">'+mp.mm.toFixed(1)+'</b> ('+(pc>=0?'+':'')+pc+'%)</span>';
    }
    var tx=$('adjTxt');
    if(tx&&tx.dataset.h!==txt){
      tx.dataset.h=txt; tx.innerHTML=txt;
      if(renderAdj._anim){tx.classList.remove('fade'); void tx.offsetWidth; tx.classList.add('fade')}
    }
    renderAdj._anim=false;
  }
  document.addEventListener('change',function(e){
    if(e.target&&e.target.id==='adjChk'){ADJ_ON=e.target.checked; renderAdj._anim=true; try{localStorage.setItem('adjOn',ADJ_ON?'1':'0')}catch(x){} render(); if(typeof renderValue==='function') renderValue(); if(typeof renderSlip==='function') renderSlip()}
  });
  /* ===== minuty i historia przeciw rywalowi ===== */
  function ddmm(iso){var a=String(iso||'').split('-'); return a.length===3?a[2]+'.'+a[1]:String(iso||'')}
  function lgVal(row,k){return (COMBO[k]||[k]).reduce(function(s,x){return s+(+row[LGI[x]]||0)},0)}
  /* log sezonu: osobny plik players_log.json, wczytywany przy pierwszej potrzebie (nie przy starcie strony) */
  var LOG=null, logState='idle';
  function ensureLog(){
    if(logState!=='idle') return; logState='loading';
    fetch('players_log.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():null}).then(function(d){LOG=(d&&typeof d==='object')?d:{}; logState='done'})
      .catch(function(){LOG={}; logState='done'}).then(function(){var mb=$('minBox'); if(mb) mb.dataset.sig=''; try{render()}catch(e){}});
  }
  /* zwraca log gracza, null gdy brak, undefined gdy jeszcze się wczytuje (starsze dane mogą mieć log w samym graczu) */
  function logOf(p){if(!p) return null; if(p.lg) return p.lg; if(logState==='done') return (LOG&&LOG[p.id])||null; ensureLog(); return undefined}
  function renderMin(){
    var el=$('minBox'); if(!el) return;
    var lg=logOf(pl), sig=(pl&&(pl.id||pl.n))+'|'+logState+'|'+(lg?lg.length:0); if(el.dataset.sig===sig) return; el.dataset.sig=sig;
    if(lg===undefined){el.innerHTML='<div class="xh">Minuty</div><div class="mute xs">Wczytuję log sezonu…</div>'; return}
    if(!lg||!lg.length){el.innerHTML='<div class="xh">Minuty</div><div class="mute xs">Brak danych o minutach dla tego gracza.</div>'; return}
    var last=lg.slice(-10), mins=last.map(function(r){return +r[6]||0}), a10=mn(mins), a3=mn(mins.slice(-3)), mx=Math.max(1,Math.max.apply(null,mins));
    var df=a3-a10, ar=df>=3?'<b class="pos">↑ rośnie</b>':df<=-3?'<b class="neg">↓ spada</b>':'<b>→ stabilnie</b>';
    el.innerHTML='<div class="xh">Minuty <span class="mute">· śr. '+a10.toFixed(1)+' · ostatnie 3: '+a3.toFixed(1)+' '+ar+'</span></div>'+
      (df<=-4?'<div class="xwarn">⚠︎ Wyraźny spadek minut – typy na „powyżej” są bardziej ryzykowne.</div>':'')+
      '<div class="mbars">'+last.map(function(r){var m=+r[6]||0; return '<div class="mb" tabindex="0" data-tip="'+escH(ddmm(r[0])+' '+r[1]+': '+m+' min')+'"><span>'+m+'</span><i style="height:'+Math.max(3,Math.round(m/mx*54))+'px"></i><small>'+escH(r[1])+'</small></div>'}).join('')+'</div>';
  }
  function renderVs(){
    var el=$('vsBox'); if(!el||!pl) return;
    var opp=nextOppOf(pl); if(!opp){el.innerHTML='<div class="xh">Przeciw rywalowi</div><div class="mute xs">Brak najbliższego meczu w terminarzu.</div>'; return}
    var rows=[], src;
    var lgv=logOf(pl);
    /* po wymianie: mecze w barwach innej drużyny są oznaczone */
    if(lgv&&lgv.length){src='w tym sezonie'; lgv.forEach(function(r){if(String(r[1]).replace('@','')===opp) rows.push({d:ddmm(r[0]),h:String(r[1]).charAt(0)!=='@',v:lgVal(r,key),m:+r[6]||null,t:(r[7]&&r[7]!==pl.team)?r[7]:''})})}
    else{src='w ostatnich '+vals.length+' meczach'; (pl.o||[]).forEach(function(o,i){if(String(o).replace('@','')===opp&&vals[i]!==undefined) rows.push({d:'mecz '+(i+1),h:String(o).charAt(0)!=='@',v:vals[i],m:null})})}
    var head='<div class="xh">Przeciw '+escH(teamName(opp))+' <span class="mute">· '+src+'</span></div>';
    if(!rows.length){el.innerHTML=head+'<div class="mute xs">Nie grał jeszcze z tym rywalem '+src+'.</div>'; return}
    var hit=rows.filter(function(x){return over?x.v>line:x.v<line}).length;
    el.innerHTML=head+'<div class="vsum">Średnio <b>'+mn(rows.map(function(x){return x.v})).toFixed(1)+'</b> '+escH(UNITS[key]||'')+' · linia trafiona <b>'+hit+'/'+rows.length+'</b></div>'+
      '<div class="vsl">'+rows.slice(-5).reverse().map(function(x){var ok=over?x.v>line:x.v<line; return '<div class="vsr"><span class="mute">'+escH(x.d)+'</span><span class="mute">'+(x.h?'dom':'wyjazd')+(x.t?' · w '+escH(x.t):'')+'</span><b class="'+(ok?'pos':'neg')+'">'+x.v+'</b><span class="mute">'+(x.m?x.m+' min':'')+'</span></div>'}).join('')+'</div>';
  }
  /* małe zdjęcie gracza / logo drużyny z zapasem: lokalnie → ESPN → inicjały */
  function pAv(p,cls){
    var ini=escH(p.ini||String(p.n||'').split(' ').map(function(w){return w[0]}).slice(0,2).join(''));
    return '<span class="mav '+(cls||'')+'" aria-hidden="true">'+ini+(p.id?'<img alt="" loading="lazy" referrerpolicy="no-referrer" src="img/players/'+escH(p.id)+'.png" data-alt="https://a.espncdn.com/i/headshots/nba/players/full/'+escH(p.id)+'.png">':'')+'</span>';
  }
  function tLogo(ab){
    var tt=(NBA.p2&&NBA.p2.team)?NBA.p2.team(ab):null, id=(tt&&tt.id)||String(ab||'').toLowerCase(); if(!id) return '';
    return '<span class="tlg" aria-hidden="true"><img alt="" loading="lazy" referrerpolicy="no-referrer" src="img/teams/'+escH(id)+'.png" data-alt="https://a.espncdn.com/i/teamlogos/nba/500/'+escH(id)+'.png"></span>';
  }
  NBA.tLogo=tLogo;

  function render(){
    var hits=0;
    els.forEach(function(b,i){
      var v=vals[i]; if(v===undefined){b.style.display='none';return} b.style.display=''; var ok=over? v>line : v<line;
      if(ok) hits++;
      b.classList.toggle('miss',!ok);
      b.querySelector('span').textContent=v; var tip=(pl.o&&pl.o[i]?pl.o[i]+' · ':'')+v+' ('+(ok?'linia trafiona':'poza linią')+')'; b.setAttribute('data-tip',tip); b.setAttribute('aria-label','Mecz '+(i+1)+': '+tip); b.tabIndex=0;
      b.querySelector('i').style.height=(v/MAX*85)+'%';
    });
    var thrE=$('thr'); if(thrE){thrE.style.bottom=(line/MAX*127.5)+'px'; thrE.dataset.lv=line.toFixed(1)}
    var mp=modelP(pl,key,line,over), p=mp?mp.p:0;
    renderAdj(mp); renderMin(); renderVs();
    $('chance').innerHTML=p+'%<small>szansa</small>';
    var rb=$('rngBox');
    if(rb){
      var few=mp&&mp.n<NBA.core.CFG.MIN_GAMES_VALUE;
      rb.innerHTML=mp?('<span>Zakres niepewności: <b>'+mp.lo+'–'+mp.hi+'%</b></span><span class="mute">z '+mp.n+' '+(mp.n===1?'meczu':'meczów')+(mp.hi-mp.lo>=20?' · duży rozrzut wyników':'')+'</span>'+
        (few?'<span class="xwarn">⚠︎ Mała próba – szansa mało wiarygodna, kalkulator nie da oceny „Value ✓”.</span>':'')):'';
      rb.classList.toggle('few',!!few);
    }
    var rg=$('ring'); if(rg&&mp) rg.title='Szansa wg modelu: '+mp.p+'% (zakres '+mp.lo+'–'+mp.hi+'%)';
    var rgE=$('ring'); if(rgE){var stE=rgE.parentNode; (stE||rgE).style.setProperty('--rc',over?'var(--hit)':'var(--miss)'); rgE.style.setProperty('--p',p); if(stE) stE.classList.toggle('under',!over)}
    $('lineVal').textContent=line.toFixed(1);
    var pill=$('pill');
    if(pill){pill.textContent=(over?'POWYŻEJ ':'PONIŻEJ ')+line.toFixed(1); pill.classList.toggle('under',!over)}
    fitStat();
    $('hitrate').textContent=hits+'/'+vals.length;
    renderLive();
    var tbx=$('trendBox');
    if(tbx){
      var l5=vals.slice(-5), a5=mn(l5), df=a5-avg, th=0.05*Math.max(avg,1);
      var ar=df>th?'↑':df<-th?'↓':'→', cl=ar==='↑'?'var(--hit)':ar==='↓'?'var(--miss)':'var(--mute)';
      var hm=[], aw=[];
      vals.forEach(function(v,i){var o=pl.o&&pl.o[i]; if(o===undefined) return; (String(o).charAt(0)==='@'?aw:hm).push(v)});
      var mv=function(a){return a.length?mn(a).toFixed(1)+' ('+a.length+')':'–'};
      tbx.innerHTML='Ostatnie '+l5.length+': <b style="color:'+cl+'">'+a5.toFixed(1)+' '+ar+'</b> (śr. '+vals.length+': '+avg.toFixed(1)+') · Dom: <b>'+mv(hm)+'</b> · Wyjazd: <b>'+mv(aw)+'</b><span class="dots dots-inline" title="Ostatnie 5 meczów względem linii">'+vals.slice(-5).map(function(v){return '<i class="'+((over?v>line:v<line)?'':'l')+'"></i>'}).join('')+'</span>';
      var pb=$('pbadges');
      if(pb){
        var bd=[];
        var ij=NBA.injFor(pl.n,pl.id);
        if(ij) bd.push('<span class="bdg inj'+(ij.s==='Out'?'':' doubt')+'">'+(ij.s==='Out'?'Kontuzja':'Wątpliwy')+(ij.r?' · powrót ok. '+escH(ij.r.split('-').reverse().slice(0,2).join('.')):'')+'</span>');
        pb.innerHTML=bd.join('');
      }
    }
    $('over').setAttribute('aria-pressed',over);
    $('under').setAttribute('aria-pressed',!over);
  }
  /* tytuł statystyki, „POWYŻEJ” i kółko szansy zawsze w jednym rzędzie: zmniejsz czcionkę, a gdy to nie wystarczy – krótka nazwa */
  function fitStat(){
    var el=$('statName'), row=el&&el.parentNode; if(!el||!row) return;
    row.classList.remove('swrap'); var pl0=$('pill'); if(pl0){pl0.style.fontSize='';pl0.style.padding=''}
    var tb=document.querySelector('.tabs button[data-k="'+key+'"]'), full=K[key][0], short=tb?tb.textContent:full;
    var tries=[[full,24]]; if(short!==full) tries.push([short,18]); else tries[0][1]=18;
    var over=function(){return el.scrollWidth>el.clientWidth+1||row.scrollWidth>row.clientWidth+1};
    for(var n=0;n<tries.length;n++){
      el.textContent=tries[n][0]; el.style.fontSize='';
      if(!over()) return;
      /* wyszukiwanie binarne rozmiaru czcionki: ok. 5 pomiarów zamiast kilkunastu przy każdym kliknięciu */
      var hi=parseFloat(getComputedStyle(el).fontSize)||34, lo=tries[n][1];
      el.style.fontSize=lo+'px';
      if(!over()){
        while(hi-lo>0.5){var mid=(hi+lo)/2; el.style.fontSize=mid+'px'; if(over()) hi=mid; else lo=mid}
        el.style.fontSize=Math.floor(lo)+'px'; return;
      }
    }
    var pill=$('pill');
    if(pill){var pf=parseFloat(getComputedStyle(pill).fontSize)||18; while(over()&&pf>12){pf-=1; pill.style.fontSize=pf+'px'; pill.style.padding='1px 6px'} if(!over()) return}
    el.style.fontSize=''; el.textContent=short; if(pill){pill.style.fontSize='';pill.style.padding=''} row.classList.add('swrap');   // bardzo wąsko: zawiń zamiast ucinać
  }
  try{document.fonts&&document.fonts.ready.then(function(){fitStat()})}catch(e){}
  window.addEventListener('resize',function(){clearTimeout(fitStat._t); fitStat._t=setTimeout(fitStat,150)});
  function setStat(k){
    key=k; var d=pl.s[k]||comboOf(pl,k); if(!d) return; line=d[0]; MAX=d[1]; vals=d[2];
    avg=vals.reduce(function(a,b){return a+b},0)/vals.length;
    $('avg').textContent=avg.toFixed(1); $('avgLbl').textContent='średnia, ostatnie '+vals.length;
    var ov=pl.ov&&pl.ov[k], last=vals.length-1, noRef=!pl.opp||!!pl.real;
    $('vsMil').textContent=noRef?vals[last]:ov?ov[0]:Math.round(avg);
    $('rankMil').textContent=noRef?'–':ov?ov[1]:(((pl.n.length*7+k.length*5)%30)+1)+'.';
    $('rankLbl').textContent=noRef?'ranking rywali: brak danych w źródłach':pl.opp+' pod względem '+K[k][1]+' traconych na tej pozycji';
    if(noRef) $('vsLbl').textContent='ostatni mecz ('+pl.o[last]+')';
    var nx2=(NBA.p2&&NBA.p2.next)?NBA.p2.next(pl.team):null, g2=(pl.pos||'')[0], rk=(DVP&&nx2&&DVP[nx2.opp]&&DVP[nx2.opp][g2])?DVP[nx2.opp][g2][k]:null;
    if(rk){$('rankMil').textContent=rk+'.'; $('rankLbl').textContent=nx2.opp+': miejsce w '+K[k][1]+' traconych pozycji '+g2+' (1 = najwięcej)';}
    document.querySelectorAll('.tabs button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.k===k)});
    render();
  }
  function photo(el,url,txt){
    if(!el) return;
    var tok=(el._tok=(el._tok||0)+1);
    el.textContent=txt; if(!url) return;
    var im=new Image(); im.alt=''; im.referrerPolicy='no-referrer';
    im.onload=function(){if(el._tok!==tok) return; el.textContent=''; el.appendChild(im)};
    var i=0; im.onerror=function(){ if(++i<url.length) im.src=url[i]; }; im.src=url[0];
  }
  /* każdy krok osobno: błąd w jednym (np. niepełne dane gracza) nie zatrzymuje pozostałych */
  function safe(fn,label){try{fn()}catch(e){if(window.console) console.error('[NBA - Stats] '+label+':',e); if(NBA.logError) NBA.logError(label+': '+(e&&e.message||e))}}
  /* opts.keep = nie przełączaj pary drużyn (np. gracz otwarty z Top 3 albo jako gwiazda wybranej drużyny) */
  function setPlayer(p,opts){
    if(!p) return; opts=opts||{};
    pl=p; if(!p.s) p.s={}; if(!Array.isArray(p.o)) p.o=[];
    try{if(p.id) localStorage.setItem('lastPlayer',String(p.id))}catch(e){}
    var pn=$('pname'); if(pn) pn.textContent=p.n||''; NBA.plTeam=p.team;
    safe(function(){photo($('ini'),p.id?['img/players/'+p.id+'.png','https://a.espncdn.com/i/headshots/nba/players/full/'+p.id+'.png']:null,p.ini||'')},'zdjęcie');
    safe(plMeta,'podpis gracza');
    safe(function(){if(p.opp&&$('vsLbl')) $('vsLbl').textContent='śr. vs '+p.opp+', ostatni mecz'},'etykieta rywala');
    safe(function(){lbls.forEach(function(l,i){l.textContent=p.o[i]||'';l.style.display=p.o[i]?'':'none'})},'podpisy wykresu');
    safe(function(){
      var rc=T[p.team]?[T[p.team].w,T[p.team].l]:p.rec, w=rc?rc[0]:0, lo=rc?rc[1]:0, pct=rc&&(w+lo)?Math.round(w/(w+lo)*100):0;
      if($('recTeam')) $('recTeam').textContent=p.team+' w tym sezonie';
      if($('recPct')) $('recPct').textContent=rc?pct+'%':'–';
      if($('recBar')) $('recBar').style.width=pct+'%';
      if($('recTxt')) $('recTxt').textContent=rc?w+' zwycięstw, '+lo+' porażek'+(T[p.team]&&T[p.team].l10?' (ostatnie 10: '+T[p.team].l10+')':''):(p.recNote||'');
    },'bilans');
    safe(function(){
      /* jeśli gracz nie ma danych dla bieżącej zakładki, przejdź na punkty */
      var k=key; if(!(p.s[k]||comboOf(p,k))) k=p.s.pts?'pts':Object.keys(p.s)[0]||key;
      setStat(k);
    },'statystyki');
    safe(renderSug,'Top 3');
    if(NBA.p2 && NBA.p2.focus && !opts.keep) safe(function(){NBA.p2.focus(p.team,p.opp)},'para drużyn');
  }

  /* podpis gracza: pełna nazwa drużyny, pozycja PL/EN, następny mecz, kolor paska */
  function plMeta(){
    var p=pl; if(!p) return;
    var ps=$('psub'); if(ps) ps.textContent=teamName(p.team)+(p.pos?' · '+posName(p.pos):'')+(p.real?'':' · statystyki przykładowe');
    var cpl=$('cardPlayer'); if(cpl&&NBA.p2&&NBA.p2.colFor) cpl.style.setProperty('--acc',NBA.p2.colFor(p.team));
    var pn=$('pnext'); if(!pn) return;
    var raw=(NBA.p2&&NBA.p2.nextRaw)?NBA.p2.nextRaw(p.team):null;
    var opp=raw?raw.opp:p.opp, home=raw?raw.home:p.home, w=raw?fmtWhen(raw.ts):null;
    if(!opp){pn.innerHTML='<span class="mute">Następny mecz: brak w terminarzu</span>'; return}
    var vs=home?teamName(p.team)+' vs '+teamName(opp):teamName(p.team)+' @ '+teamName(opp);
    var when=w?(w.day+' · '+w.time):(raw&&raw.label)||p.time||'';
    pn.innerHTML='<span class="mute">Następny mecz:</span> '+escH(vs)+(when?' <span class="mute">·</span> '+escH(when):'');
  }
  NBA.plMeta=plMeta;
  var q=$('q'), sug=$('sug');
  function norm(t){return t.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
  function matches(){var t=norm(q.value.trim());return P.filter(function(p){return !t||norm(p.n).indexOf(t)>-1||norm(p.team).indexOf(t)>-1})}
  function showSug(){
    var m=matches(); sug.innerHTML='';
    if(!m.length){var li=document.createElement('li');li.className='none';li.textContent='Brak gracza w prototypie. Spróbuj: '+P.map(function(p){return p.n.split(' ').pop()}).join(', ');sug.appendChild(li)}
    m.slice(0,40).forEach(function(p){
      var li=document.createElement('li'), b=document.createElement('button');
      b.type='button'; b.innerHTML='<span class="sgl">'+pAv(p)+'<span>'+escH(p.n)+'</span></span><span class="sgt mute">'+tLogo(p.team)+escH(p.team||'')+'</span>';
      b.onclick=function(){choose(p)}; li.appendChild(b); sug.appendChild(li);
    });
    sug.hidden=false; q.setAttribute('aria-expanded','true');
  }
  function hide(){sug.hidden=true; q.setAttribute('aria-expanded','false')}
  function choose(p){q.value=p.n; hide(); setPlayer(p)}
  q.addEventListener('input',showSug);
  q.addEventListener('focus',showSug);
  q.addEventListener('keydown',function(e){
    if(e.key==='Enter'){var m=matches(); if(m.length) choose(m[0]); e.preventDefault()}
    if(e.key==='Escape') hide();
  });
  document.addEventListener('click',function(e){if(!e.target.closest('.search')) hide()});

  var sugTeams=['LAL','MIL'];
  var UNIT={pts:'pkt',reb:'zb.',ast:'as.'};
  function nrmN(t){return String(t).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
  function ncdf(z){var t=1/(1+0.2316419*Math.abs(z)),d=0.3989423*Math.exp(-z*z/2),p=d*t*(0.3193815+t*(-0.3565638+t*(1.781478+t*(-1.821256+t*1.330274))));return z>0?1-p:p}
  function mn(v){return v.reduce(function(x,y){return x+y},0)/v.length}
  function escH(t){return NBA.core.esc(t)}
  /* rodzaj urazu z ESPN po polsku */
  var INJ_PL={knee:'kolano',hamstring:'mięsień dwugłowy uda',ankle:'kostka',calf:'łydka',foot:'stopa',toe:'palec u stopy',illness:'choroba',back:'plecy',shoulder:'bark',achilles:'ścięgno Achillesa',hip:'biodro',hand:'dłoń',leg:'noga',heel:'pięta',groin:'pachwina',thumb:'kciuk',wrist:'nadgarstek',oblique:'mięśnie skośne brzucha',abdomen:'brzuch',rest:'odpoczynek',concussion:'wstrząśnienie mózgu',quadriceps:'mięsień czworogłowy uda',suspension:'zawieszenie',elbow:'łokieć',finger:'palec',neck:'szyja',face:'twarz',nose:'nos',eye:'oko',chest:'klatka piersiowa',shin:'goleń',personal:'sprawy osobiste',rib:'żebra',ribs:'żebra'};
  function injReason(ij,miss){
    if(!ij) return {cls:'doubt',txt:'nie zagrał w ostatnim meczu drużyny'};
    var susp=/suspen/i.test(ij.s||'')||/suspen/i.test(ij.d||''), d=String(ij.d||'').trim(), dl=INJ_PL[d.toLowerCase()]||d;
    var st=susp?'Zawieszenie':ij.s==='Out'?'Kontuzja':'Wątpliwy';
    var txt=st+(dl&&!(susp&&/zawiesz/.test(dl))?': '+dl:'');
    if(ij.r) txt+=' · powrót ok. '+ij.r.split('-').reverse().slice(0,2).join('.');
    else if(ij.s==='Out'&&!susp) txt+=' · brak daty powrotu';
    return {cls:(ij.s==='Out'||susp)?'':'doubt',txt:txt};
  }
  function injMark(name,out,id){
    var ij=NBA.injFor(name,id), miss=out&&out.indexOf(nrmN(name))>-1;
    if(!ij&&!miss) return '';
    var t=ij?((ij.s==='Out'?'Kontuzja':'Wątpliwy')+(ij.d?' ('+ij.d+')':'')):'Nie zagrał w ostatnim meczu drużyny';
    return '<span class="injw'+(!ij||(ij.s!=='Out'&&!/suspen/i.test(ij.s||''))?' doubt':'')+'" title="'+escH(t)+'" aria-label="'+escH(t)+'">⚠︎</span>';
  }
  function renderSug(){
    var box=$('topBox'); if(!box) return;
    var a=sugTeams[0], b=sugTeams[1], c=(NBA.p2&&NBA.p2.ctx)?NBA.p2.ctx(a,b):null;
    var KS=[['pts','Punkty'],['reb','Zbiórki'],['ast','Asysty']], html='';
    if(!P.filter(function(p){return p.team===a||p.team===b}).length){box.innerHTML='<span class="mute">Brak graczy tych drużyn w danych. Wczytaj nba_data.json.</span>'; return}
    [a,b].forEach(function(tm,ti){
      var out=c?(ti===0?c.A:c.B).out:[], tc=(NBA.p2&&NBA.p2.colFor)?NBA.p2.colFor(tm):'#7c5cff';
      var cols=KS.map(function(ks){
        return P.filter(function(p){return p.team===tm&&p.s[ks[0]]&&p.s[ks[0]][2].length>=3})
          .map(function(p){return {p:p,m:mn(p.s[ks[0]][2])}}).sort(function(x,y){return y.m-x.m}).slice(0,3);
      });
      /* nagłówek drużyny: logo + pełna nazwa na tle w jej barwie */
      html+='<tr class="tmh"><th colspan="3" scope="colgroup"><span class="tmh-in" style="--tc:'+tc+'">'+tLogo(tm)+'<b>'+escH(teamName(tm))+'</b></span></th></tr>';
      for(var i=0;i<3;i++){
        html+='<tr class="r'+(i+1)+'">';
        cols.forEach(function(col,ci){
          var e=col[i];
          html+='<td>'+(e?'<button type="button" class="tpb" style="--tc:'+tc+'" data-n="'+escH(e.p.n)+'" data-id="'+escH(e.p.id||'')+'" data-k="'+KS[ci][0]+'" aria-label="'+escH(e.p.n)+', '+(i+1)+'. miejsce, '+e.m.toFixed(1)+'"><span class="tpav">'+pAv(e.p,'tp')+'<i class="rk" aria-hidden="true">'+(i+1)+'</i></span><span class="tpname">'+escH(e.p.n)+injMark(e.p.n,out,e.p.id)+'</span><b class="tpv">'+e.m.toFixed(1)+'</b></button>':'–')+'</td>';
        });
        html+='</tr>';
      }
    });
    /* lista przyczyn pod tabelą */
    var seen={}, notes=[];
    [a,b].forEach(function(tm,ti){
      var out=c?(ti===0?c.A:c.B).out:[];
      KS.forEach(function(ks){
        P.filter(function(p){return p.team===tm&&p.s[ks[0]]&&p.s[ks[0]][2].length>=3})
          .map(function(p){return {p:p,m:mn(p.s[ks[0]][2])}}).sort(function(x,y){return y.m-x.m}).slice(0,3)
          .forEach(function(e){
            var key=nrmN(e.p.n); if(seen[key]) return;
            var ij=NBA.injFor(e.p.n,e.p.id), miss=out.indexOf(key)>-1;
            if(!ij&&!miss) return; seen[key]=1;
            var rs=injReason(ij,miss);
            notes.push('<li><span class="injw '+rs.cls+'">\u26A0\uFE0E</span> <b>'+escH(e.p.n)+'</b> <span class="mute">('+escH(tm)+')</span> – '+escH(rs.txt)+'</li>');
          });
      });
    });
    box.innerHTML='<table class="top3"><thead><tr><th scope="col">Punkty</th><th scope="col">Zbiórki</th><th scope="col">Asysty</th></tr></thead><tbody>'+html+'</tbody></table>'+
      (notes.length?'<ul class="injnotes">'+notes.join('')+'</ul>':'');
    alignTop3();
  }
  /* w każdym wierszu Top 3 nazwiska dostają wysokość najdłuższego – zdjęcia, nazwiska i wartości stoją równo */
  function alignTop3(){
    var box=$('topBox'); if(!box) return;
    box.querySelectorAll('tbody tr').forEach(function(tr){
      var ns=tr.querySelectorAll('.tpname'); ns.forEach(function(n){n.style.minHeight=''});
      var mx=0; ns.forEach(function(n){mx=Math.max(mx,n.offsetHeight)});
      if(mx) ns.forEach(function(n){n.style.minHeight=mx+'px'});
    });
  }
  window.addEventListener('resize',function(){clearTimeout(alignTop3._t); alignTop3._t=setTimeout(alignTop3,150)});
  try{document.fonts&&document.fonts.ready.then(alignTop3)}catch(e){}
  $('topBox').addEventListener('click',function(e){var b=e.target.closest('.tpb'); if(b&&NBA.openPlayer) NBA.openPlayer(b.dataset.n,b.dataset.id,b.dataset.k)});
  function showTab(){}
  var UNITS={pts:'pkt',reb:'zb.',ast:'as.',tpm:'trójek',pr:'pkt+zb.',pa:'pkt+as.',ra:'zb.+as.',pra:'pkt+zb.+as.'};
  /* ===== wspólne: szansa modelu, kursy, podatek (liczby i stałe w NBA.core) ===== */
  var CORE=NBA.core, CFG=CORE.CFG, parseOdds=CORE.parseOdds;
  /* gracz po id; po nazwisku tylko przy dokładnym dopasowaniu (bez szukania fragmentu – to dopasowywało złych graczy) */
  function findP(x){
    if(!x) return null;
    if(x.id){var byId=P.filter(function(p){return String(p.id)===String(x.id)})[0]; if(byId) return byId}
    var t=nrmN(x.n||''); if(!t) return null;
    var same=P.filter(function(p){return nrmN(p.n)===t});
    return same.length===1?same[0]:null;
  }
  function legModel(p,k,line,over){return modelP(p,k,line,over)}
  /* klucz meczu: najpierw dzisiejszy mecz z ESPN (trwający lub przed startem), potem następny z terminarza */
  function gameKeyOf(p){
    var g=(LIVE.games||[]).filter(function(x){return !x.off&&x.state!=='post'&&(x.home.ab===p.team||x.away.ab===p.team)})[0];
    if(g) return [g.home.ab,g.away.ab].sort().join('-');
    var o=nextOppOf(p); return o?[p.team,o].sort().join('-'):'';
  }
  /* szansa aktualna z modelu (kalkulator) */
  function liveChance(x){
    if(!x||x.type==='team') return null;
    var p=findP(x); return p?legModel(p,x.k,x.line,x.over):null;
  }
  function money(v){return v.toFixed(2).replace('.',',')+' zł'}
  function pct(v){return (v>=0?'+':'')+(v*100).toFixed(1).replace('.',',')+'%'}
  function pc1(v){return (v*100).toFixed(1).replace('.',',')+'%'}
  function typeTxt(x){if(x&&x.type==='team') return (x.label||'Punkty')+': '+(x.over?'powyżej ':'poniżej ')+Number(x.line).toFixed(1)+' pkt'; return (K[x.k]?K[x.k][0]:x.k)+': '+(x.over?'powyżej ':'poniżej ')+Number(x.line).toFixed(1)+' '+(UNITS[x.k]||'')}
  /* „przedmiot” typu: ten sam gracz+statystyka albo ta sama suma meczu / punkty drużyny */
  function subjectOf(x){
    if(x.type==='team') return /^gtot/.test(x.k)?'gtot:'+(x.g||x.n):'tpts:'+(x.team||x.n);
    return 'p:'+(x.id||nrmN(x.n))+':'+x.k;
  }
  function sameLeg(a,b){return subjectOf(a)===subjectOf(b)&&Number(a.line)===Number(b.line)&&!!a.over===!!b.over}

  /* ===== Kalkulator Value Betów ===== */
  var vals2=[]; try{vals2=JSON.parse(localStorage.getItem('value1')||'[]')}catch(e){} if(!Array.isArray(vals2)) vals2=[];
  var undoPrev=null, undoT=null;
  function saveVal(){try{localStorage.setItem('value1',JSON.stringify(vals2))}catch(e){}}
  /* w kalkulatorze zostaje tylko ostatnio dodany typ; jeśli poprzedni miał wpisany kurs i nie trafił do kuponu – można cofnąć */
  function putValue(it){
    var prev=vals2[0];
    var inSlip=prev&&slip2.some(function(s){return sameLeg(s,prev)});
    if(prev&&String(prev.odds||'').trim()&&!inSlip&&!sameLeg(prev,it)){
      undoPrev=prev; clearTimeout(undoT); undoT=setTimeout(function(){undoPrev=null; renderValue()},10000);
    } else undoPrev=null;
    vals2=[it]; saveVal(); renderValue(); return true;
  }
  function addValue(p,k,ln,ov){
    var mp=legModel(p,k,ln,ov);
    return putValue({id:p.id||'',n:p.n,team:p.team,k:k,line:ln,over:ov,p:mp?mp.p:null,lo:mp?mp.lo:null,ng:mp?mp.n:null,g:gameKeyOf(p),odds:''});
  }
  NBA.addValueItem=function(it){return putValue(it)};
  function valueRowInfo(x){
    var lm=liveChance(x), c=lm?lm.p:(typeof x.p==='number'?x.p:null), lo=lm?lm.lo:(x.lo!=null?x.lo:c), hi=lm?lm.hi:(x.hi!=null?x.hi:c), ng=lm?lm.n:x.ng;
    var o=parseOdds(x.odds), hint=CORE.oddsHint(x.odds), v=CORE.verdict(c,lo,o,ng);
    var h='';
    if(hint) h+='<span class="vbadge vv-no">'+CORE.esc(hint)+'</span>';
    else{
      h+='<span class="vbadge '+v.cls+'">'+CORE.esc(v.txt)+'</span>';
      if(v.ev!==null){
        h+='<span>'+(CFG.TAX?'EV po podatku':'EV')+' <b class="'+(v.ev>=0?'pos':'neg')+'">'+pct(v.ev)+'</b></span><span class="mute">ostrożnie '+pct(v.evLo)+'</span>';
      }
    }
    /* kurs, od którego typ zaczyna się opłacać PO podatku 12% (bez podatku byłoby 100/c) */
    return {html:h,fair:c?(100/c/(1-CFG.TAX)):null,c:c,lo:lo,hi:hi,ng:ng,o:o,bad:!!hint};
  }
  function renderValue(){
    var box=$('vlList'); if(!box) return; box.innerHTML='';
    if(undoPrev){
      var u=document.createElement('div'); u.className='vundo';
      u.innerHTML='<span>Zastąpiono poprzedni typ: <b></b></span><button type="button" class="ld" data-act="undo">Cofnij</button>';
      u.querySelector('b').textContent=undoPrev.n+' – '+typeTxt(undoPrev)+', kurs '+undoPrev.odds;
      box.appendChild(u);
    }
    if(!vals2.length){box.insertAdjacentHTML('beforeend','<div class="mute vempty">Brak typów. Na karcie gracza albo przy wykresie drużyny wybierz linię i kierunek, a potem kliknij „+ Value”.</div>'); return}
    vals2.forEach(function(x,i){
      var inf=valueRowInfo(x), d=document.createElement('div'); d.className='vrow'; d.dataset.i=i;
      d.innerHTML='<div class="vhead"><div><b></b><small class="mute"></small></div><button type="button" class="x" data-act="del" aria-label="Usuń z kalkulatora">×</button></div>'+
        '<div class="vmeta"><span class="vt"></span><span>Szansa <b class="vc"></b> <span class="mute vr"></span></span><span class="mute" title="Przy niższym kursie typ jest stratny (z uwzględnieniem podatku, jeśli jest liczony)">opłaca się od kursu <b class="vf"></b></span></div>'+
        '<div class="vinp"><label><span class="sr">Kurs bukmachera</span><input type="text" inputmode="decimal" autocomplete="off" placeholder="Kurs, np. 1,85" class="vodds"></label><button type="button" class="addp" data-act="slip">+ Kupon</button></div>'+
        '<div class="vres" aria-live="polite"></div><div class="vmsg" aria-live="polite"></div>';
      d.querySelector('b').textContent=x.n; d.querySelector('small').textContent=x.sub||teamName(x.team);
      d.querySelector('.vt').textContent=typeTxt(x);
      d.querySelector('.vc').textContent=inf.c==null?'–':inf.c+'%';
      d.querySelector('.vr').textContent=(inf.c!=null&&inf.lo!=null&&inf.hi!=null)?'(zakres '+inf.lo+'–'+inf.hi+'%'+(inf.ng?', '+inf.ng+' meczów':'')+')':'';
      d.querySelector('.vf').textContent=inf.fair?inf.fair.toFixed(2).replace('.',','):'–';
      var oi=d.querySelector('.vodds'); oi.value=x.odds||''; oi.classList.toggle('bad',inf.bad);
      d.querySelector('.vres').innerHTML=inf.html;
      box.appendChild(d);
    });
  }
  /* dodanie do kuponu: blokada sprzecznych typów, ostrzeżenie o tym samym meczu */
  function addToSlip(x){
    var lm=liveChance(x), leg={id:x.id||'',n:x.n,team:x.team,k:x.k,line:x.line,over:x.over,
      p:lm?lm.p:x.p, lo:lm?lm.lo:x.lo, ng:lm?lm.n:x.ng, g:x.g||'', odds:parseOdds(x.odds), at:Date.now()};
    if(x.type==='team'){leg.type='team'; leg.label=x.label; leg.sub=x.sub}
    var same=slip2.filter(function(s){return sameLeg(s,leg)})[0];
    if(same){same.odds=leg.odds; saveSlip(); renderSlip(); return {ok:true,msg:'Zaktualizowano kurs w kuponie.'}}
    var clash=slip2.filter(function(s){return subjectOf(s)===subjectOf(leg)})[0];
    if(clash) return {ok:false,msg:'W kuponie jest już „'+typeTxt(clash)+'” dla '+clash.n+'. Dwa typy na tę samą statystykę wykluczają się albo dublują – usuń najpierw tamten.'};
    slip2.push(leg); saveSlip(); renderSlip();
    var sg=leg.g&&slip2.filter(function(s){return s!==leg&&s.g===leg.g}).length;
    return {ok:true,msg:sg?'Dodano. Uwaga: w kuponie jest już typ z tego samego meczu – typy są powiązane.':''};
  }
  (function(){
    var box=$('vlList'); if(!box) return;
    box.addEventListener('input',function(e){
      var inp=e.target.closest('.vodds'); if(!inp) return; var row=inp.closest('.vrow'), x=vals2[+row.dataset.i]; if(!x) return;
      x.odds=inp.value; saveVal(); var inf=valueRowInfo(x), r=row.querySelector('.vres'); if(r) r.innerHTML=inf.html; inp.classList.toggle('bad',inf.bad);
    });
    box.addEventListener('keydown',function(e){if(e.key==='Enter'&&e.target.closest('.vodds')){var b=e.target.closest('.vrow').querySelector('[data-act="slip"]'); if(b) b.click()}});
    box.addEventListener('click',function(e){
      var b=e.target.closest('[data-act]'); if(!b) return;
      if(b.dataset.act==='undo'){if(undoPrev){vals2=[undoPrev]; undoPrev=null; clearTimeout(undoT); saveVal(); renderValue()} return}
      var row=b.closest('.vrow'); if(!row) return; var i=+row.dataset.i, x=vals2[i]; if(!x) return;
      if(b.dataset.act==='del'){vals2.splice(i,1); saveVal(); renderValue(); return}
      var msg=row.querySelector('.vmsg');
      if(!parseOdds(x.odds)){var inp=row.querySelector('.vodds'); if(inp){inp.focus(); inp.classList.add('need'); setTimeout(function(){inp.classList.remove('need')},1200)} if(msg) msg.textContent=CORE.oddsHint(x.odds)||'Wpisz kurs bukmachera.'; return}
      var res=addToSlip(x);
      if(msg){msg.textContent=res.msg; msg.className='vmsg'+(res.ok?'':' err')}
      if(res.ok){b.textContent='Dodano ✓'; setTimeout(function(){b.textContent='+ Kupon'},1200)}
    });
    var cl=$('vlClear'); if(cl) cl.onclick=function(){vals2=[]; undoPrev=null; saveVal(); renderValue()};
  })();

  /* ===== Mój kupon ===== */
  var slip2=[]; try{slip2=JSON.parse(localStorage.getItem('slip2')||'[]')}catch(e){} if(!Array.isArray(slip2)) slip2=[];
  var stake=CFG.STAKE;
  function saveSlip(){try{localStorage.setItem('slip2',JSON.stringify(slip2))}catch(e){}}
  function legP(x){return typeof x.p==='number'?x.p:null}   // szansa zapisana w chwili dodania
  function renderSlip(){
    var body=$('slBody'); if(!body) return; body.innerHTML='';
    if(!slip2.length){body.innerHTML='<li class="legempty"><b>Kupon jest pusty</b><span>Kliknij „+ Value” przy graczu albo punktach drużyny, wpisz kurs w kalkulatorze i dodaj typ przyciskiem „+ Kupon”.</span></li>'; renderSlipSum(); return}
    slip2.forEach(function(x,i){
      var pr=legP(x), lm=liveChance(x), fp=x.type!=='team'?findP(x):null, missingP=x.type!=='team'&&!fp;
      var tm=x.type==='team'?x.team:(fp&&fp.team)||x.team||'', tc=(tm&&NBA.p2&&NBA.p2.colFor)?NBA.p2.colFor(tm):'#7c5cff';
      var pic=x.type==='team'?(tm&&!/^gtot/.test(x.k)?tLogo(tm):'<span class="leggame" aria-hidden="true">Σ</span>'):pAv(fp||{n:x.n},'lg');
      var li=document.createElement('li'); li.className='leg'+(pr===null?'':pr>=55?' hi':pr<45?' lo':'');
      li.style.setProperty('--tc',tc);
      li.innerHTML='<span class="legno" aria-hidden="true">'+(i+1)+'</span><span class="legpic">'+pic+'</span>'+
        '<span class="legtx"><b class="legn"></b><span class="legt"></span><small class="mute legs2"></small></span>'+
        '<span class="legp" title="Szansa z modelu z chwili dodania do kuponu"><b></b><small>szansa</small></span>'+
        '<label class="lego"><small>kurs</small><input type="text" inputmode="decimal" class="sodds" aria-label="Kurs dla typu '+escH(x.n)+'" placeholder="–"></label>'+
        '<button type="button" class="x" title="Usuń z kuponu" aria-label="Usuń z kuponu: '+escH(x.n)+'">×</button>';
      li.querySelector('.legn').textContent=x.n;
      li.querySelector('.legt').textContent=typeTxt(x);
      li.querySelector('.legs2').textContent=missingP?'gracza nie ma w aktualnych danych':(x.sub||(tm?teamName(tm):''));
      var c=li.querySelector('.legp b'); c.textContent=pr===null?'–':pr+'%';
      if(lm&&pr!==null&&Math.abs(lm.p-pr)>=3) li.querySelector('.legp small').innerHTML='<span class="tnow">teraz '+lm.p+'%</span>';
      var oi=li.querySelector('.sodds'); oi.value=x.odds?String(x.odds).replace('.',','):''; oi.dataset.i=i;
      if(x.odds&&!parseOdds(x.odds)) oi.classList.add('bad');
      li.querySelector('.x').dataset.i=i;
      body.appendChild(li);
    });
    renderSlipSum();
  }
  function renderSlipSum(){
    var box=$('slSum'); if(!box) return;
    if(!slip2.length){box.innerHTML=''; return}
    var prob=1, odds=1, cntP=0, missing=0, games={}, linked=0;
    slip2.forEach(function(x){var c=legP(x), o=parseOdds(x.odds); if(c!==null){prob*=c/100; cntP++} if(o) odds*=o; else missing++; if(x.g){games[x.g]=(games[x.g]||0)+1}});
    Object.keys(games).forEach(function(g){if(games[g]>1) linked+=games[g]});
    var n=slip2.length, h='', pay=missing?null:CORE.payout(stake,odds);
    var nt=n+' '+(n===1?'typ':(n%10>=2&&n%10<=4&&(n%100<10||n%100>=20)?'typy':'typów'));
    /* bohater kuponu: możliwa wygrana, obok kurs łączny i stawka */
    h+='<div class="shero"><div class="shw"><small>Możliwa wygrana</small><b>'+(missing?'–':money(pay.win))+'</b>'+
       (missing?'':'<span class="'+(pay.profit>=0?'pos':'neg')+'">'+(pay.profit>=0?'+':'')+money(pay.profit)+' · '+pct(pay.profitPct)+'</span>')+'</div>'+
       '<div class="shk"><div><small>Kurs łączny</small><b>'+(missing?'–':odds.toFixed(2).replace('.',','))+'</b><span class="mute">'+nt+'</span></div>'+
       '<div><small>Stawka</small><b>'+money(stake)+'</b><span class="mute">stała</span></div></div></div>';
    if(missing){h+='<div class="snote">Uzupełnij poprawny kurs (1,01–50) przy '+missing+' '+(missing===1?'typie':'typach')+', żeby policzyć wygraną.</div>'}
    else{
      var ev=cntP===n?prob*odds*(1-CFG.TAX)-1:null, bk=1/odds;
      h+='<div class="srows">'+
        (CFG.TAX?'<div><span>Podatek '+Math.round(CFG.TAX*100)+'% od stawki</span><span>−'+money(stake*CFG.TAX)+'</span></div>'+
        '<div><span>Stawka po podatku</span><span>'+money(pay.net)+'</span></div>':'<div><span>Podatek od stawki</span><span>pokrywa bukmacher</span></div>')+
        (pay.big?'<div><span>Podatek 10% (wygrana powyżej 2280 zł)</span><span>−'+money(pay.bigTax)+'</span></div>':'')+
        '<div><span>Czysty zysk</span><span class="'+(pay.profit>=0?'pos':'neg')+'">'+money(pay.profit)+'</span></div>'+
        '</div>';
      /* model kontra bukmacher: dwa paski w tej samej skali */
      var mx=Math.max(ev!==null?prob:0,bk)||1;
      h+='<div class="smb">'+
        (ev!==null?'<div class="smr"><span>Łączna szansa wg modelu</span><span class="smt"><i class="m" style="width:'+(prob/mx*100).toFixed(1)+'%"></i></span><b>'+pc1(prob)+'</b></div>':'')+
        '<div class="smr"><span>Szansa wg bukmachera</span><span class="smt"><i class="k" style="width:'+(bk/mx*100).toFixed(1)+'%"></i></span><b>'+pc1(bk)+'</b></div>'+
        (ev!==null?'<div class="sev '+(ev>=0?'pos':'neg')+'"><span>'+(CFG.TAX?'Value kuponu po podatku':'Value kuponu')+'</span><b>'+pct(ev)+'</b></div>':'')+
        '</div>';
    }
    if(linked) h+='<div class="xwarn" role="note"><b>Powiązane typy</b><span>'+linked+' typy dotyczą tego samego meczu. Łączna szansa liczona jak dla niezależnych typów może być zawyżona.</span></div>';
    box.innerHTML=h;
  }
  (function(){
    var body=$('slBody');
    if(body){
      body.addEventListener('click',function(e){var b=e.target.closest('.x'); if(!b) return; slip2.splice(+b.dataset.i,1); saveSlip(); renderSlip()});
      body.addEventListener('input',function(e){var t=e.target.closest('.sodds'); if(!t) return; var x=slip2[+t.dataset.i]; if(!x) return; var o=parseOdds(t.value); x.odds=o||t.value; t.classList.toggle('bad',!!t.value.trim()&&!o); saveSlip(); renderSlipSum()});
    }
    var ab=$('addValue');
    if(ab) ab.onclick=function(){addValue(pl,key,line,over); var b=this; b.textContent='Dodano ✓'; setTimeout(function(){b.textContent='+ Value'},1200)};
    var sc=$('slClear'); if(sc) sc.onclick=function(){slip2=[]; saveSlip(); renderSlip()};
  })();
  /* przełącznik „gra bez podatku”: zapamiętany w przeglądarce, zmienia ocenę value, kurs opłacalności i kupon */
  (function(){
    var cb=$('noTax'), on=false;
    try{on=localStorage.getItem('noTax')==='1'}catch(e){}
    function apply(){CFG.TAX=on?0:CFG.TAX_RATE}
    apply();
    if(!cb) return;
    cb.checked=on;
    cb.addEventListener('change',function(){
      on=cb.checked; apply();
      try{localStorage.setItem('noTax',on?'1':'0')}catch(e){}
      renderValue(); renderSlip();
    });
  })();
  renderSlip(); renderValue();
  document.addEventListener('click',function(ev){var b=ev.target.closest&&ev.target.closest('.bnav button'); if(!b) return; var e=document.getElementById(b.dataset.go); if(e&&NBA.expandCard) NBA.expandCard(e); if(e&&e.scrollIntoView) e.scrollIntoView({behavior:'smooth',block:'start'})});
  var ESPN='https://site.api.espn.com/apis/site/v2/sports/basketball/nba/', AB={GS:'GSW',NY:'NYK',NO:'NOP',SA:'SAS',UTAH:'UTA',WSH:'WAS'}, liveT=null, liveErr=false;
  function abx(x){return AB[x]||x}
  /* zapytanie do ESPN z limitem czasu: zawieszone połączenie nie zatrzyma odświeżania */
  function jget(u){
    var ctl=typeof AbortController==='function'?new AbortController():null, t=ctl?setTimeout(function(){ctl.abort()},CFG.FETCH_TIMEOUT):0;
    return fetch(u,{cache:'no-store',signal:ctl?ctl.signal:undefined})
      .then(function(r){if(!r.ok) throw new Error(r.status); return r.json()})
      .then(function(d){clearTimeout(t); return d},function(e){clearTimeout(t); throw e});
  }
  function statVal(s,k){return COMBO[k]?COMBO[k].reduce(function(t,x){return t+(s[x]||0)},0):(s[k]||0)}
  function liveFor(p){
    var g=LIVE.games.filter(function(x){return x.home.ab===p.team||x.away.ab===p.team})[0]; if(!g) return null;
    var b=LIVE.box[g.id], st=b&&b.players&&b.players[nrmN(p.n).replace(/[^a-z ]/g,'')];
    return {g:g,st:st};
  }
  function renderLive(){
    var el=$('liveBox'); if(!el) return;
    var r=liveFor(pl);
    if(!r||!r.st||r.g.state==='pre'||r.g.off){el.innerHTML=''; return}
    var s=r.st, v=statVal(s,key), live=r.g.state==='in', okNow=over?v>line:v<line, cls=over?(v>line?'ok':''):(v>line?'bad':'');
    var need=over?(v>line?' · zaliczona ✓':' · brakuje jeszcze '+(Math.floor(line)+1-v)):(v>line?' · przekroczona':' · na razie pod linią');
    /* tempo: z minut gracza (średnia z logu sezonu) albo z czasu meczu */
    /* czas meczu z NBA.core: obsługuje „5:21” i same sekundy „34.5” w ostatniej minucie oraz dogrywki (po 5 min) */
    var proj=null, gm=NBA.core.gameMinutes(r.g.period,r.g.clock);
    if(live&&gm.elapsed>=4){
      var lg=logOf(pl), avgMin=lg&&lg.length?mn(lg.slice(-10).map(function(x){return +x[6]||0})):null;
      if(avgMin&&s.min>=4) proj=v/s.min*Math.max(avgMin*(gm.total/48),s.min);
      else proj=v*gm.total/Math.min(gm.total,gm.elapsed);
    }
    var pct=Math.max(0,Math.min(100,line>0?v/line*100:0)), barCol=over?(v>line?'var(--hit)':'var(--violet)'):(v>line?'var(--miss)':'var(--hit)');
    var projTxt=proj===null?'':'<span>Tempo: ok. <b class="'+((over?proj>line:proj<line)?'pos':'neg')+'">'+proj.toFixed(1)+'</b> na koniec meczu</span>';
    el.innerHTML='<div class="lv '+cls+'"><span>'+(live?'<span class="livetag"><i aria-hidden="true"></i>Na żywo</span> '+escH(plDetail(r.g.detail)):'Mecz zakończony')+'</span>'+
      '<span class="mute">'+escH(r.g.away.ab)+' '+escH(r.g.away.score)+'–'+escH(r.g.home.score)+' '+escH(r.g.home.ab)+'</span>'+
      '<div class="lprog"><div class="lpt"><b>'+escH(K[key][0])+': '+v+'</b><span class="mute"> / '+line.toFixed(1)+need+'</span></div>'+
      '<div class="lpbar" role="progressbar" aria-valuemin="0" aria-valuemax="'+line+'" aria-valuenow="'+v+'"><i style="width:'+pct+'%;background:'+barCol+'"></i></div></div>'+
      projTxt+
      '<span class="mute">'+s.pts+' pkt · '+s.reb+' zb. · '+s.ast+' as. · '+s.tpm+' trójek'+(s.min?' · '+s.min+' min':'')+'</span></div>';
  }
  /* tłumaczenie statusu ESPN (bez angielskiego „Final”) */
  function plDetail(t){
    t=String(t||'');
    if(/^final/i.test(t)) return '';
    return t.replace(/^Halftime$/i,'Przerwa').replace(/^End of (\d)(st|nd|rd|th)( Quarter)?$/i,'Koniec $1. kwarty').replace(/^End of OT$/i,'Koniec dogrywki').replace(/OT/g,'dogr.');
  }
  function parseGames(d){
    return ((d&&d.events)||[]).map(function(e){
      var c=(e.competitions||[])[0]||{}, cs=c.competitors||[], h=cs.filter(function(x){return x.homeAway==='home'})[0]||{}, a=cs.filter(function(x){return x.homeAway==='away'})[0]||{}, st=(e.status&&e.status.type)||{};
      var sn=String(st.name||'')+' '+String(st.detail||st.shortDetail||''), off=/postpon/i.test(sn)?'Przełożony':/cancel/i.test(sn)?'Odwołany':/suspend/i.test(sn)?'Przerwany':/delay/i.test(sn)?'Opóźniony':'';
      return {id:e.id,state:st.state,off:off,detail:st.shortDetail||st.detail||'',date:e.date,period:(e.status&&e.status.period)||0,clock:(e.status&&e.status.displayClock)||'',home:{ab:abx((h.team||{}).abbreviation),score:h.score,logo:(h.team||{}).logo||''},away:{ab:abx((a.team||{}).abbreviation),score:a.score,logo:(a.team||{}).logo||''}};
    });
  }
  /* --- wybór dnia meczowego: -1 poprzedni zakończony, 0 dziś, 1 następny --- */
  var DAYV=0, OTHER={}, otherBusy={};
  function etToday(){return NBA.core.etDate(new Date())}
  function shiftDay(iso,n){var d=new Date(iso+'T12:00:00Z'); d.setUTCDate(d.getUTCDate()+n); return d.toISOString().slice(0,10)}
  function loadOther(dir){
    var key=String(dir), c=OTHER[key];
    if(c&&Date.now()-c.at<10*6e4){renderLiveList(); return}
    if(otherBusy[key]) return; otherBusy[key]=true; renderLiveList();
    var base=LIVE.day||etToday(), step=0;
    function tryDay(){
      step++; if(step>10){OTHER[key]={at:Date.now(),date:null,games:[]}; otherBusy[key]=false; renderLiveList(); return}
      var day=shiftDay(base,dir*step);
      jget(ESPN+'scoreboard?dates='+day.replace(/-/g,'')).then(function(d){
        var gs=parseGames(d);
        if(dir<0) gs=gs.filter(function(g){return g.state==='post'||g.off});
        if(!gs.length) return tryDay();
        OTHER[key]={at:Date.now(),date:day,games:gs}; otherBusy[key]=false; renderLiveList();
      }).catch(function(){OTHER[key]={at:Date.now(),date:null,games:[],err:true}; otherBusy[key]=false; renderLiveList()});
    }
    tryDay();
  }
  (function(){
    var seg=document.querySelector('.dayseg'); if(!seg) return;
    seg.addEventListener('click',function(e){
      var b=e.target.closest('button[data-day]'); if(!b) return;
      DAYV=+b.dataset.day;
      seg.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',String(x===b))});
      if(DAYV===0) renderLiveList(); else loadOther(DAYV);
    });
  })();
  function fmtDay(iso){if(!iso) return ''; var d=new Date(iso+'T12:00:00Z'); try{var t=d.toLocaleDateString('pl-PL',{weekday:'long',day:'2-digit',month:'2-digit',timeZone:'UTC'}); return t.charAt(0).toUpperCase()+t.slice(1)}catch(e){return iso}}
  function renderLiveList(){
    var box=$('liveList'); if(!box) return; box.innerHTML='';
    var ttl=$('liveTitle'), dt=$('liveDate'), games, day;
    if(ttl) ttl.textContent=DAYV===0?'Dzisiejsze mecze':DAYV<0?'Ostatni dzień meczowy':'Następny dzień meczowy';
    if(DAYV===0){
      games=LIVE.games; day=LIVE.day;
      if(dt) dt.textContent=day?fmtDay(day)+' (czas USA)':'';
      if(liveErr&&!games.length){box.innerHTML='<span class="mute">Brak połączenia z ESPN. Spróbuj ponownie za chwilę.</span>'; return}
      if(!games.length){box.innerHTML='<span class="mute">Brak meczów w dzisiejszym terminarzu ESPN.</span>'; return}
    } else {
      var c=OTHER[String(DAYV)];
      if(!c||otherBusy[String(DAYV)]){if(dt) dt.textContent=''; box.innerHTML='<div class="gm skel"></div><div class="gm skel"></div><div class="gm skel"></div>'; return}
      games=c.games; day=c.date;
      if(dt) dt.textContent=day?fmtDay(day)+' (czas USA)':'';
      if(c.err){box.innerHTML='<span class="mute">Brak połączenia z ESPN. Spróbuj ponownie za chwilę.</span>'; return}
      if(!games.length){box.innerHTML='<span class="mute">Brak meczów w najbliższych 10 dniach.</span>'; return}
    }
    games.forEach(function(g){
      var bt=document.createElement('button'); bt.type='button'; bt.className='gm'+(g.state==='in'&&!g.off?' live':'');
      var as=+g.away.score, hs=+g.home.score, post=g.state==='post'&&!g.off, pre=g.state==='pre'||(!!g.off&&g.off!=='Opóźniony'&&g.off!=='Przerwany');
      var aw=post&&as>hs, hw=post&&hs>as;
      var tm=function(t){
        var tt=(NBA.p2&&NBA.p2.team)?NBA.p2.team(t.ab):null, id=(tt&&tt.id)||String(t.ab||'').toLowerCase();
        var alt=t.logo||'https://a.espncdn.com/i/teamlogos/nba/500/'+id+'.png';
        return '<span class="tm" data-ab="'+escH(t.ab||'')+'" title="'+escH(teamName(t.ab))+' – pokaż po lewej"><span class="glogo" aria-hidden="true">'+escH(t.ab||'')+(id?'<img alt="" referrerpolicy="no-referrer" src="img/teams/'+escH(id)+'.png" data-alt="'+escH(alt)+'">':'')+'</span></span>'};
      var sc=pre?'<span class="mute">–</span>':'<span class="'+(aw?'w':'')+'">'+escH(g.away.score)+'</span> – <span class="'+(hw?'w':'')+'">'+escH(g.home.score)+'</span>';
      var st='';
      if(g.off) st='<span class="offg">'+escH(g.off)+'</span>';
      else if(g.state==='in') st='<span class="livetag"><i aria-hidden="true"></i>Na żywo</span>'+(plDetail(g.detail)?' · '+escH(plDetail(g.detail)):'');
      else if(post) st='Koniec';
      else {var w=fmtWhen(g.date); st=w?'Start '+escH(w.time):''}
      bt.innerHTML=tm(g.away)+'<span class="sc">'+sc+'</span>'+tm(g.home)+(st?'<span class="st">'+st+'</span>':'');
      bt.setAttribute('aria-label',teamName(g.away.ab)+' @ '+teamName(g.home.ab)+(pre?'':', wynik '+g.away.score+':'+g.home.score));
      /* kliknięta drużyna trafia na lewo (jako „Drużyna”), rywal na prawo */
      bt.onclick=function(e){
        var t=e.target.closest&&e.target.closest('.tm'), A=t&&t.dataset.ab?t.dataset.ab:g.away.ab, B=A===g.home.ab?g.away.ab:g.home.ab;
        try{if(NBA.p2) NBA.p2.focus(A,B)}catch(err){if(window.console) console.error('[NBA - Stats] para drużyn:',err)}
        try{if(NBA.openStar) NBA.openStar(A)}catch(err){if(window.console) console.error('[NBA - Stats] gwiazda drużyny:',err)}
        var ct=$('cardTeams'); if(ct&&window.innerWidth<=1000&&ct.scrollIntoView) ct.scrollIntoView({behavior:'smooth',block:'start'});
      };
      box.appendChild(bt);
    });
  }
  function parseBox(d){
    var out={};
    ((d.boxscore&&d.boxscore.players)||[]).forEach(function(t){
      (t.statistics||[]).forEach(function(st){
        var L=st.labels||st.names||[], iM=L.indexOf('MIN'), iP=L.indexOf('PTS'), iR=L.indexOf('REB'), iA=L.indexOf('AST'), i3=L.indexOf('3PT');
        (st.athletes||[]).forEach(function(a){
          var n=a.athlete&&a.athlete.displayName; if(!n||!a.stats||!a.stats.length) return;
          var g=function(i){return i>=0?a.stats[i]:null};
          out[nrmN(n).replace(/[^a-z ]/g,'')]={pts:+g(iP)||0,reb:+g(iR)||0,ast:+g(iA)||0,tpm:parseInt(String(g(i3)||'0').split('-')[0])||0,min:parseInt(String(g(iM)||'0'))||0};
        });
      });
    });
    return out;
  }
  /* oficjalna pierwsza piątka z danych meczu ESPN: składy przedmeczowe (jeśli ESPN je poda) albo box score (od rozpoczęcia meczu) */
  function parseStarters(d){
    var out={}, add=function(ab,list){ab=abx(ab); if(ab&&list.length>=5&&!out[ab]) out[ab]=list.slice(0,5)};
    ((d&&d.rosters)||[]).forEach(function(r){
      add((r.team||{}).abbreviation,(r.roster||[]).filter(function(x){return x.starter}).map(function(x){var a=x.athlete||{}; return {n:a.displayName||'',id:String(a.id||'')}}));
    });
    ((d&&d.boxscore&&d.boxscore.players)||[]).forEach(function(t){
      var list=[];
      (t.statistics||[]).forEach(function(st){(st.athletes||[]).forEach(function(a){if(a.starter&&a.athlete) list.push({n:a.athlete.displayName||'',id:String(a.athlete.id||'')})})});
      add((t.team||{}).abbreviation,list);
    });
    return out;
  }
  var LINEUP_CHECK_FAR=30*6e4, LINEUP_CHECK_NEAR=5*6e4;
  function loadBoxes(){
    var teams=[pl&&pl.team,sugTeams[0],sugTeams[1]], ids={}, now=Date.now();
    /* mecze trwające i zakończone oraz nadchodzące w ciągu 2 h — przed meczem szukamy oficjalnych składów:
       co 30 min, a od 30 min przed rozpoczęciem co 5 min (do momentu, aż ESPN poda piątki obu drużyn) */
    LIVE.games.forEach(function(g){
      if(g.off||(teams.indexOf(g.home.ab)<0&&teams.indexOf(g.away.ab)<0)) return;
      if(g.state!=='pre'){ids[g.id]=g; return}
      var left=Date.parse(g.date)-now, c=LIVE.box[g.id];
      if(!(left<120*6e4)) return;
      if(c&&c.starters&&c.starters[g.home.ab]&&c.starters[g.away.ab]) return;
      var every=left<=30*6e4?LINEUP_CHECK_NEAR:LINEUP_CHECK_FAR;
      if(!c||!c.t||now-c.t>=every-5000) ids[g.id]=g;
    });
    return Promise.all(Object.keys(ids).map(function(id){
      var g=ids[id], c=LIVE.box[id];
      if(c&&c.final&&g.state==='post') return null;
      return jget(ESPN+'summary?event='+id).then(function(d){LIVE.box[id]={players:parseBox(d),starters:parseStarters(d),final:g.state==='post',t:Date.now()}}).catch(function(){LIVE.box[id]=Object.assign({players:{},starters:{}},c||{},{t:Date.now()})});
    })).then(function(){if(NBA.p2&&NBA.p2.relineup) try{NBA.p2.relineup()}catch(e){}});
  }
  /* oficjalna piątka drużyny w dzisiejszym meczu albo null */
  NBA.officialLineup=function(team){
    var g=(LIVE.games||[]).filter(function(x){return !x.off&&(x.home.ab===team||x.away.ab===team)})[0], b=g&&LIVE.box[g.id];
    return (b&&b.starters&&b.starters[team])||null;
  };
  var polling=false;   // jedno sprawdzanie naraz – starsza odpowiedź nie nadpisze nowszej
  function pollLive(){
    if(polling) return;
    if(document.hidden){clearTimeout(liveT); liveT=setTimeout(pollLive,30000); return}
    polling=true;
    jget(ESPN+'scoreboard').then(function(d){
      LIVE.games=parseGames(d);
      LIVE.day=(d.day&&d.day.date)||etToday();
      liveErr=false; return loadBoxes();
    }).catch(function(){liveErr=true}).then(function(){
      polling=false;
      try{renderLiveList(); renderLive()}catch(e){if(window.console) console.error('[NBA - Stats] wyniki na żywo:',e)}
      clearTimeout(liveT); liveT=setTimeout(pollLive,LIVE.games.some(function(g){return g.state==='in'})?30000:120000);
    });
  }
  document.addEventListener('visibilitychange',function(){if(!document.hidden){clearTimeout(liveT); pollLive()}});
  window.addEventListener('load',function(){pollLive()});
  NBA.sug=function(a,b){sugTeams=[a,b];renderSug(); if(LIVE.games.length) loadBoxes().then(renderLive)};
  /* najpopularniejszy gracz drużyny: najwięcej punktów (+ połowa zbiórek i asyst) w ostatnich meczach */
  /* „gwiazda” drużyny = najwyższa średnia punktów + połowa zbiórek i asyst (min. 3 mecze);
     gracz z kontuzją (Out) jest pomijany, jeśli jest ktoś zdrowy */
  function starOf(team){
    var best=null, bs=-1, bestAny=null, ba=-1;
    P.forEach(function(p){
      if(p.team!==team||!p.s||!p.s.pts||!p.s.pts[2]||p.s.pts[2].length<3) return;
      var sc=mn(p.s.pts[2])+0.5*((p.s.reb?mn(p.s.reb[2]):0)+(p.s.ast?mn(p.s.ast[2]):0));
      if(sc>ba){ba=sc; bestAny=p}
      var ij=NBA.injFor(p.n,p.id); if(ij&&(ij.s==='Out'||/suspen/i.test(ij.s||''))) return;
      if(sc>bs){bs=sc; best=p}
    });
    return best||bestAny;
  }
  NBA.openStar=function(team){
    var f=starOf(team); if(!f||f===pl) return;
    if(q) q.value=''; setPlayer(f,{keep:true});
  };
  NBA.openPlayer=function(n,id,k){
    var t=nrmN(n), f=P.filter(function(p){return id&&String(p.id)===String(id)})[0]||P.filter(function(p){return nrmN(p.n)===t})[0];
    if(!f){$('loadMsg').textContent='Brak danych gracza '+n+' w wczytanym pliku.';return}
    setPlayer(f,{keep:true}); safe(function(){if(f.s[k||'pts']||comboOf(f,k)) setStat(k||'pts')},'zakładka');
    var h=$('pname'); if(h&&h.scrollIntoView) h.scrollIntoView({behavior:'smooth',block:'center'});
  };
  $('plus').onclick=function(){line=Math.min(MAX+0.5,line+1);render()};
  $('minus').onclick=function(){line=Math.max(0.5,line-1);render()};
  $('over').onclick=function(){over=true;render()};
  $('under').onclick=function(){over=false;render()};
  document.querySelectorAll('.tabs button').forEach(function(b){b.onclick=function(){setStat(b.dataset.k)}});
  var T={};
  function loadTeams(arr){
    if(!Array.isArray(arr)||!arr.length) throw new Error('empty');
    T={}; arr.forEach(function(t){T[t.team]=t});
    $('loadMsg').textContent='Wczytano drużyn: '+arr.length+'.'; setPlayer(pl);
  }
  function loadData(arr){
    if(!Array.isArray(arr)||!arr.length) throw new Error('empty');
    P.length=0; arr.forEach(function(p){P.push(p)});
    q.value=''; setPlayer(P[0]);
    $('loadMsg').textContent='Wczytano graczy: '+P.length+'.';
  }
  $('teamBtn').onclick=function(){$('tfile').click()};
  $('tfile').onchange=function(){
    var f=this.files[0]; if(!f) return;
    var r=new FileReader();
    r.onload=function(){
      try{ loadTeams(JSON.parse(r.result)); try{localStorage.setItem('teams',r.result)}catch(e){} }
      catch(e){ $('loadMsg').textContent='Nieprawidłowy plik teams.json.' }
    };
    r.readAsText(f);
  };
  try{ var st=localStorage.getItem('teams'); if(st){ T={}; JSON.parse(st).forEach(function(t){T[t.team]=t}) } }catch(e){}
  $('allBtn').onclick=function(){$('allFile').click()};
  $('allFile').onchange=function(){
    var f=this.files[0]; if(!f) return;
    var r=new FileReader();
    r.onload=function(){
      try{
        var d=JSON.parse(r.result);
        DVP=d.dvp||null; DVPX=d.dvpx||null; NBA.INJ=d.injuries||null; NBA.INJID=d.injuries_id||null; try{localStorage.setItem("inj",JSON.stringify(NBA.INJ)); localStorage.setItem("injid",JSON.stringify(NBA.INJID))}catch(e){} try{localStorage.setItem("dvp",JSON.stringify(DVP)); localStorage.setItem("dvpx",JSON.stringify(DVPX))}catch(e){}
        if(d.teams){ loadTeams(d.teams); try{localStorage.setItem('teams',JSON.stringify(d.teams))}catch(e){} }
        if(d.detail&&NBA.p2){ NBA.p2.setData(d.detail.teams,d.detail.h2h); try{localStorage.setItem('tdetail',JSON.stringify(d.detail))}catch(e){} }
        if(d.players){ loadData(d.players); try{localStorage.setItem('players',JSON.stringify(d.players))}catch(e){} }
        $('loadMsg').textContent='Wczytano wszystko: graczy '+(d.players||[]).length+', drużyn '+(d.teams||[]).length+(d.detail?', z H2H i składami.':'.');
      }catch(e){ $('loadMsg').textContent='Nieprawidłowy plik nba_data.json.' }
    };
    r.readAsText(f);
  };
  $('loadBtn').onclick=function(){$('file').click()};
  $('file').onchange=function(){
    var f=this.files[0]; if(!f) return;
    var r=new FileReader();
    r.onload=function(){
      try{ loadData(JSON.parse(r.result)); try{localStorage.setItem('players',r.result)}catch(e){} }
      catch(e){ $('loadMsg').textContent='Nieprawidłowy plik players.json.' }
    };
    r.readAsText(f);
  };
    try{ var saved=localStorage.getItem('players'); if(saved){ var lp=localStorage.getItem('lastPlayer'); loadData(JSON.parse(saved)); var f0=lp&&P.filter(function(x){return String(x.id)===lp})[0]; if(f0) setPlayer(f0,{keep:true}); } else setPlayer(P[0]); }
  catch(e){ setPlayer(P[0]); }
  window.addEventListener('load',function(){
    var ap=document.querySelector('.app'); if(ap) ap.classList.add('loading');
    var stage='net';
    fetch('nba_data.json',{cache:'no-cache'}).then(function(r){if(!r.ok) throw new Error('http'); return r.json()}).then(function(d){
      /* najpierw sprawdzamy kształt pliku – niczego nie podmieniamy, jeśli jest niepełny */
      stage='bad';
      if(!d||!Array.isArray(d.players)||!d.players.length||!d.detail||!d.detail.teams||!Object.keys(d.detail.teams).length) throw new Error('niepełny plik danych');
      stage='apply';
      // 1. DVP + kontuzje
      DVP=d.dvp||null; DVPX=d.dvpx||null; NBA.INJ=d.injuries||null; NBA.INJID=d.injuries_id||null;
      try{localStorage.setItem("dvpx",JSON.stringify(DVPX)); localStorage.setItem("injid",JSON.stringify(NBA.INJID))}catch(e){}
      try{localStorage.setItem("inj",JSON.stringify(NBA.INJ))}catch(e){}
      try{localStorage.setItem("dvp",JSON.stringify(DVP))}catch(e){}
      // 2. drużyny (bilanse, kolory, składy)
      if(d.teams){ loadTeams(d.teams); try{localStorage.setItem('teams',JSON.stringify(d.teams))}catch(e){} }
      // 3. gracze (zapamiętani – gdy następnym razem pobranie się nie uda, strona pokaże ostatnie dane, a nie przykładowe)
      if(d.players){ loadData(d.players); try{localStorage.setItem('players',JSON.stringify(d.players)); localStorage.setItem('savedAt',String(Date.now()))}catch(e){} }
      // 4. H2H + składy + porównanie — MUSI być po loadTeams
      if(d.detail&&NBA.p2){
        NBA.p2.setData(d.detail.teams,d.detail.h2h);
        try{localStorage.setItem('tdetail',JSON.stringify(d.detail))}catch(e){}
        var sched=d.detail.h2h&&d.detail.h2h._schedule;
        if(sched&&sched.length&&NBA.sug){ NBA.sug(sched[0].home,sched[0].away); }
        if(sched&&sched.length&&NBA.p2.focus){ NBA.p2.focus(sched[0].home,sched[0].away); if(NBA.openStar) NBA.openStar(sched[0].home); }
      }
      // 5. odśwież top3 i kupon po wszystkim
      renderSug(); renderSlip(); renderValue();
      if($('loadMsg')) $('loadMsg').textContent='';
    }).catch(function(err){
      /* brak pliku albo sieci, uszkodzony plik albo błąd strony: jasno mówimy, co się stało i co widać */
      if(stage!=='net'&&window.console) console.error('[NBA - Stats] wczytywanie danych ('+stage+'):',err);
      var lm=$('loadMsg'); if(!lm) return;
      var at=0; try{at=+localStorage.getItem('savedAt')||0}catch(e){}
      var saved=false; try{saved=!!localStorage.getItem('players')}catch(e){}
      var why=stage==='net'?'Nie udało się pobrać nowych danych':stage==='bad'?'Plik danych na serwerze jest niepełny':'Błąd przy wczytywaniu nowych danych';
      if(stage==='apply') lm.textContent='Błąd przy wczytywaniu nowych danych – część strony może pokazywać starsze dane. Odśwież stronę.';
      else lm.textContent=saved?(why+' – pokazuję zapisane'+(at?' z '+new Date(at).toLocaleString('pl-PL',{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'}):'')+'.'):(stage==='bad'?'Plik danych na serwerze jest niepełny':'Nie udało się pobrać danych')+' – widać tylko dane PRZYKŁADOWE.';
      lm.classList.add('warnmsg');
    }).then(function(){if(ap) ap.classList.remove('loading')});
    setTimeout(function(){if(ap) ap.classList.remove('loading')},10000);
  });
})();
</script>
<script>
(function(){
  var NBA=window.NBA=window.NBA||{};
  var $=function(s,r){return (r||document).querySelector(s)};
  var T={
   LAL:{n:"Los Angeles Lakers",c:"#7a3fc0",rec:[10,2],next:{opp:"MIL",home:false,ts:""},p:[128,115,124,131,112,127,118,134,124,120],o:[118,121,110,125,109,119,126,121,118,113],
    pl:[["Luka Dončić",12,36.2,58],["LeBron James",11,33.1,45],["Austin Reaves",12,34.0,50],["Rui Hachimura",10,28.4,33],["Deandre Ayton",9,26.7,25],["Jarred Vanderbilt",3,20.2,8]]},
   MIL:{n:"Milwaukee Bucks",c:"#1f8a4c",rec:[5,7],p:[112,120,108,118,125,110,116,122,109,119],o:[118,115,114,121,119,108,120,125,112,117],
    pl:[["Giannis Antetokounmpo",12,34.8,52],["Myles Turner",12,30.1,40],["Kyle Kuzma",11,29.5,36],["Bobby Portis",7,25.0,22],["Ryan Rollins",6,27.3,28],["Gary Trent Jr.",4,22.1,10]]},
   DEN:{n:"Denver Nuggets",c:"#4f86c6",rec:[5,4],p:[118,125,110,121,127,116,123,119,112,124],o:[112,119,115,118,121,114,117,122,108,120],
    pl:[["Nikola Jokić",9,35.0,62],["Jamal Murray",9,33.2,48],["Aaron Gordon",9,31.0,41],["Christian Braun",9,30.4,44],["Cam Johnson",8,28.6,30],["Peyton Watson",1,22.0,12]]},
   GSW:{n:"Golden State Warriors",c:"#3a6fd8",rec:[8,3],p:[114,121,127,109,118,125,111,122,116,119],o:[110,118,119,112,114,120,108,117,113,115],
    pl:[["Stephen Curry",11,32.8,55],["Jimmy Butler",11,31.5,46],["Draymond Green",10,27.9,38],["Brandin Podziemski",8,29.2,35],["Moses Moody",6,24.8,20],["Jonathan Kuminga",5,23.0,15]]},
   BOS:{n:"Boston Celtics",c:"#1fa85a",rec:[9,2],p:[121,115,130,118,124,112,127,120,116,123],o:[108,112,119,110,115,109,118,111,114,116],
    pl:[["Jayson Tatum",11,34.4,57],["Jaylen Brown",11,33.0,51],["Derrick White",11,31.2,47],["Payton Pritchard",8,28.5,30],["Neemias Queta",7,24.1,22],["Sam Hauser",3,21.0,9]]},
   SAS:{n:"San Antonio Spurs",c:"#8a8d8f",rec:[9,2],p:[117,124,110,126,119,113,122,115,128,121],o:[111,118,108,120,114,109,121,110,119,116],
    pl:[["Victor Wembanyama",11,31.9,54],["De’Aaron Fox",11,32.4,50],["Stephon Castle",10,30.2,42],["Devin Vassell",10,29.0,37],["Keldon Johnson",5,24.6,18],["Harrison Barnes",4,23.3,14]]}
  };
  var H={
   "LAL-MIL":[["09.01.2026","LAL",118,"MIL",112],["18.03.2026","MIL",121,"LAL",125],["02.04.2026","LAL",110,"MIL",107]],
   "DEN-GSW":[["14.12.2025","GSW",119,"DEN",127],["22.02.2026","DEN",113,"GSW",116],["05.04.2026","GSW",121,"DEN",118]],
   "BOS-SAS":[["11.01.2026","SAS",106,"BOS",117],["29.03.2026","BOS",124,"SAS",110],["01.02.2026","SAS",112,"BOS",109]],
   "GSW-LAL":[["26.12.2025","LAL",116,"GSW",120],["15.03.2026","GSW",111,"LAL",114],["21.10.2026","LAL",127,"GSW",105]]
  };
  var keys, ta=$('#ta'), tb=$('#tb');
  function fill(sa,sb){
    keys=Object.keys(T).sort();
    [ta,tb].forEach(function(s){s.innerHTML='';keys.forEach(function(k){var o=document.createElement('option');o.value=k;o.textContent=T[k].n;s.appendChild(o)})});
    ta.value=T[sa]?sa:keys[0]; tb.value=T[sb]?sb:keys[1];
  }
  fill('LAL','MIL');

  var normCdf=NBA.core.ncdf;   // dystrybuanta rozkładu normalnego
  function mean(a){return a.reduce(function(x,y){return x+y},0)/a.length}

  function Chart(el){
    el.className='box';
    el.innerHTML='<div class="stat"><div class="chead"><div class="trow"><span class="big" data-t></span><span class="pill" data-p></span></div><div class="cavg" data-h></div></div><div class="ring" data-r><span data-c></span></div></div>'+
      '<div class="chart"><div class="bars" data-b></div><div class="lbl" data-l></div></div>'+
      '<div class="ctrl"><button data-d="-5">−5</button><button data-d="-1">−1</button><span class="line" data-v></span><button data-d="1">+1</button><button data-d="5">+5</button></div>'+
      '<div class="modes cmodes" role="group" aria-label="Kierunek i kalkulator"><button type="button" data-o="1" aria-pressed="true">Powyżej</button><button type="button" data-o="0" aria-pressed="false">Poniżej</button>'+
      '<button type="button" class="addp" data-val title="Przenieś ten typ do kalkulatora value betów">+ Value</button></div>';
    var st={v:[],line:0,over:true,title:'',lo:0,hi:1,p:null,meta:null}, barEls=[], thrEl=null;
    /* słupki tworzone raz na zestaw danych (animacja wzrostu), potem tylko płynne zmiany – jak na karcie gracza */
    function build(){
      var bx=$('[data-b]',el); if(!bx) return;
      var v=st.v; st.lo=Math.min.apply(null,v)-12; st.hi=Math.max.apply(null,v)+12; if(st.hi<=st.lo) st.hi=st.lo+1;
      bx.innerHTML=''; barEls=[];
      v.forEach(function(x){var b=document.createElement('div'); b.className='bar'; b.tabIndex=0; b.innerHTML='<span></span><i></i>'; bx.appendChild(b); barEls.push(b)});
      thrEl=document.createElement('div'); thrEl.className='thr'; bx.appendChild(thrEl);
      var lb=$('[data-l]',el); if(lb) lb.innerHTML=v.map(function(_,i){return '<span>'+(i+1)+'</span>'}).join('');
    }
    function render(){
      var v=st.v, m=mean(v), lo=st.lo, hi=st.hi;
      barEls.forEach(function(b,ix){var x=v[ix], ok=st.over?x>st.line:x<st.line, tip=(st.tips&&st.tips[ix])||('Mecz '+(ix+1)+': '+x);
        b.classList.toggle('miss',!ok); b.setAttribute('data-tip',tip); b.setAttribute('aria-label',tip+' – '+(ok?'linia trafiona':'poza linią'));
        b.querySelector('span').textContent=x; b.querySelector('i').style.height=((x-lo)/(hi-lo)*85)+'%'});
      if(thrEl){thrEl.style.bottom=Math.max(0,Math.min(150,(st.line-lo)/(hi-lo)*127.5))+'px'; thrEl.dataset.lv=st.line.toFixed(1)}
      /* rozkład normalny z NBA.core (odchylenie z próby n−1, min. 6 pkt) + zakres niepewności */
      var nm=NBA.core.normalModel(v,st.line)||{pOver:0,lo:0,hi:0,n:0}, pr=function(x){return Math.round(x*100)};
      var p=pr(st.over?nm.pOver:1-nm.pOver); st.p=p; st.plo=pr(st.over?nm.lo:1-nm.hi); st.phi=pr(st.over?nm.hi:1-nm.lo); st.n=nm.n;
      $('[data-c]',el).innerHTML=p+'%<small>szansa</small>';
      $('[data-r]',el).title='Szansa: '+p+'% (zakres '+st.plo+'–'+st.phi+'%)';
      var rgC=$('[data-r]',el), stC=rgC.parentNode; stC.style.setProperty('--rc',st.over?'var(--hit)':'var(--miss)'); stC.classList.toggle('under',!st.over); rgC.style.setProperty('--p',p);
      $('[data-v]',el).textContent=st.line.toFixed(1);
      $('[data-t]',el).textContent=st.title;
      var pl=$('[data-p]',el); pl.textContent=(st.over?'POWYŻEJ ':'PONIŻEJ ')+st.line.toFixed(1); pl.classList.toggle('under',!st.over);
      var S=st.all, hasS=S&&S.length;
      $('[data-h]',el).innerHTML='<div>Średnia sezonu: <b>'+(hasS?mean(S).toFixed(1):'–')+'</b>'+(hasS?'':' <span class="mute">(po aktualizacji danych)</span>')+'</div><div>Średnia '+v.length+' meczów: <b>'+m.toFixed(1)+'</b></div><div class="mute">Zakres szansy: '+st.plo+'–'+st.phi+'%</div>';
      el.querySelectorAll('[data-o]').forEach(function(b){b.setAttribute('aria-pressed',(b.dataset.o==='1')===st.over)});
    }
    el.querySelectorAll('[data-d]').forEach(function(b){b.onclick=function(){st.line=Math.max(0.5,st.line+Number(b.dataset.d));render()}});
    el.querySelectorAll('[data-o]').forEach(function(b){b.onclick=function(){st.over=b.dataset.o==='1';render()}});
    var vb=$('[data-val]',el);
    if(vb) vb.onclick=function(){
      var m=st.meta; if(!m||!NBA.addValueItem) return;
      NBA.addValueItem({type:'team',n:m.n,sub:m.sub,k:m.k,label:m.label,team:m.team||'',g:m.g||'',line:st.line,over:st.over,p:st.p,lo:st.plo,hi:st.phi,ng:st.n,odds:''});
      vb.textContent='Dodano ✓'; setTimeout(function(){vb.textContent='+ Value'},1200);
    };
    return {set:function(title,v,all,tips,meta){st.title=title;st.v=v||[];st.all=all||null;st.tips=tips||null;st.meta=meta||null;st.line=Math.round(mean(st.v))+0.5;build();render()}};
  }
  var c1=Chart($('#c1')), c2=Chart($('#c2'));

  var TC=NBA.colors||{};
  function baseCol(k){return (T[k]&&T[k].c)||(TC[k]&&TC[k][0])||('hsl('+((k.charCodeAt(0)*47+k.charCodeAt(1)*31+(k.charCodeAt(2)||0)*17)%360)+',45%,40%)')}
  /* --- rozróżnianie podobnych kolorów dwóch drużyn --- */
  function toRgb(c){
    c=String(c||'').trim(); var m;
    if(c.charAt(0)==='#'){var h=c.slice(1); if(h.length===3) h=h.replace(/./g,'$&$&'); var n=parseInt(h,16); return isNaN(n)?null:[n>>16&255,n>>8&255,n&255]}
    if((m=c.match(/hsl\(\s*([\d.]+)\s*,\s*([\d.]+)%\s*,\s*([\d.]+)%/i))){
      var H=+m[1]/360,S=+m[2]/100,L=+m[3]/100;
      if(!S) return [L*255,L*255,L*255];
      var q2=L<.5?L*(1+S):L+S-L*S, p2=2*L-q2;
      var f=function(t){if(t<0)t+=1;if(t>1)t-=1;return t<1/6?p2+(q2-p2)*6*t:t<.5?q2:t<2/3?p2+(q2-p2)*(2/3-t)*6:p2};
      return [f(H+1/3)*255,f(H)*255,f(H-1/3)*255];
    }
    return null;
  }
  function cdist(a,b){var x=toRgb(a),y=toRgb(b); if(!x||!y) return 999; var rm=(x[0]+y[0])/2,dr=x[0]-y[0],dg=x[1]-y[1],db=x[2]-y[2];
    return Math.sqrt((2+rm/256)*dr*dr+4*dg*dg+(2+(255-rm)/256)*db*db)}
  var SIM=150, PAL=['#FFC72C','#3dd6ff','#1fae74','#b18cff','#ff8a3d','#ff5fa2','#c4ced4'];
  function pairCols(a,b){
    var ca=baseCol(a), cb=baseCol(b);
    if(cdist(ca,cb)>=SIM) return [ca,cb];
    var cand=[(TC[b]||[])[1]].concat(PAL).filter(Boolean);
    for(var i=0;i<cand.length;i++){if(cdist(ca,cand[i])>=SIM) return [ca,cand[i]]}
    return [ca,cand.sort(function(x,y){return cdist(ca,y)-cdist(ca,x)})[0]];
  }
  var CUR={a:null,b:null,ca:null,cb:null};
  function setPair(a,b){var pc=pairCols(a,b); CUR={a:a,b:b,ca:pc[0],cb:pc[1]}}
  function col(k){if(k&&k===CUR.a) return CUR.ca; if(k&&k===CUR.b) return CUR.cb; return baseCol(k)}
  function badge(k){var id=T[k]&&T[k].id?eh(T[k].id):''; return '<div class="logo" style="--tc:'+col(k)+'" aria-hidden="true">'+eh(k)+(id?'<img alt="" referrerpolicy="no-referrer" src="img/teams/'+id+'.png" data-alt="https://a.espncdn.com/i/teamlogos/nba/500/'+id+'.png">':'')+'</div>'}
  function injOf(name,id){return NBA.injFor?NBA.injFor(name,id):null}
  function injTag(name,sure,id){
    var x=injOf(name,id);
    if(!x) return '<div class="tag'+(sure?'':' maybe')+'">'+(sure?'PEWNY':'MOŻLIWY')+'</div>';
    var d=x.r?('powrót ok. '+x.r.split('-').reverse().slice(0,2).join('.')):'brak daty powrotu';
    return '<div class="tag inj'+(x.s==='Out'?'':' doubt')+'">'+(x.s==='Out'?'KONTUZJA':'WĄTPLIWY')+'<small>'+eh(d)+'</small></div>';
  }
  /* produkcja gracza z ostatnich meczów (pkt + zb. + as.) */
  function prodOf(name,id){
    var P0=NBA.P||[], f=P0.filter(function(x){return id&&String(x.id)===String(id)})[0]||P0.filter(function(x){return nrm(x.n)===nrm(name)})[0];
    if(!f||!f.s) return 0;
    return ['pts','reb','ast'].reduce(function(s,k){var v=f.s[k]&&f.s[k][2]; return s+(v&&v.length?mean(v):0)},0);
  }
  function isOut(name){var x=injOf(name); return !!x&&(x.s==='Out'||/suspen/i.test(x.s||''))}
  /* najlepsza piątka: regularne starty + minuty + produkcja; kontuzjowani (Out) zastąpieni kolejnymi */
  function bestFive(t){
    var pl=(t&&t.pl)||[];
    var ranked=pl.map(function(p){var n=p[4]||12, sr=n?p[1]/n:0; return {p:p,sc:10*sr+0.5*(p[2]||0)+prodOf(p[0],p[6])+(n>=2?0:-15)}})
      .sort(function(a,b){return b.sc-a.sc});
    var top=[], out=[];
    ranked.forEach(function(e){if(top.length>=5) return; if(isOut(e.p[0])){if((e.p[1]/(e.p[4]||12))>=0.5) out.push(e.p)} else top.push(e.p)});
    return {top:top,out:out};
  }
  /* skład: oficjalna piątka z ESPN (gdy ogłoszona) albo przewidywana; przerysowanie tylko przy zmianie */
  function lineup(k,el,hd){
    if(!el) return;
    var t=T[k]; if(!t||!t.pl||!t.pl.length){el.innerHTML='<span class="mute">Brak danych o składzie.</span>'; el.dataset.sig=''; return}
    var off=NBA.officialLineup?NBA.officialLineup(k):null, bf, top;
    if(off){
      top=off.map(function(st){return t.pl.filter(function(p){return (st.id&&String(p[6])===st.id)||nrm(p[0])===nrm(st.n)})[0]||[st.n,0,0,null,0,1,st.id]});
      bf={top:top,out:[]};
    } else {bf=bestFive(t); top=bf.top}
    var sig=k+'|'+(off?'O':'P')+'|'+top.map(function(p){return p[6]||p[0]}).join(',')+'|'+bf.out.length;
    var h=$(hd);
    if(h) h.innerHTML='<span class="lh-pre">'+(off?'Skład':'Przewidywany skład')+' – </span><span class="lh-team">'+eh((t&&t.n)||k)+'</span>'+(off?'<span class="lh-chip">oficjalny</span>':'');
    if(el.dataset.sig===sig) return; el.dataset.sig=sig;
    var outHtml=bf.out.length?'<div class="outl"><span class="injw">\u26A0\uFE0E</span> Poza składem: '+bf.out.map(function(p){var x=injOf(p[0]); return '<b>'+eh(p[0])+'</b>'+(x&&x.r?' (powrót ok. '+eh(x.r.split('-').reverse().slice(0,2).join('.'))+')':'')}).join(', ')+'</div>':'';
    el.innerHTML=courtHtml(top,k)+outHtml+top.map(function(p){
      var ini=eh(String(p[0]).split(' ').map(function(w){return w[0]}).slice(0,2).join('')), sure=p[1]/(p[4]||12)>=0.8, id=eh(p[6]||''), ij=injOf(p[0],p[6]);
      return '<div class="pl" data-id="'+id+'" data-n="'+eh(p[0])+'" tabindex="0" role="button" title="Pokaż kartę gracza" aria-label="'+eh(p[0])+' – pokaż kartę gracza"><div class="av" style="background:'+col(k)+'" aria-hidden="true">'+ini+(id?'<img alt="" referrerpolicy="no-referrer" src="img/players/'+id+'.png" data-alt="https://a.espncdn.com/i/headshots/nba/players/full/'+id+'.png">':'')+(ij?'<span class="idot'+(ij.s==='Out'?'':' doubt')+'" title="'+(ij.s==='Out'?'Kontuzja':'Wątpliwy')+'"></span>':'')+'</div>'+
        '<div><b>'+eh(p[0])+'</b><small>w składzie '+(+p[1]||0)+'/'+(+p[4]||12)+' · śr. '+(+p[2]||0).toFixed(1)+' min'+(p[3]==null?'':' · gra 4 kwarty w '+(+p[3]||0)+'% meczów')+'</small></div>'+
        (off?'<div class="tag start">START</div>':injTag(p[0],sure,p[6]))+'</div>'}).join('');
  }
  /* zapas dla obrazków: lokalny plik → ESPN (data-alt) → usunięcie (zostają inicjały); bez inline onerror */
  document.addEventListener('error',function(e){var im=e.target; if(!im||im.tagName!=='IMG'||!im.dataset) return; if(im.dataset.alt&&!im.dataset.t){im.dataset.t='1'; im.src=im.dataset.alt} else if(im.closest('.mav,.tlg,.glogo,.logo,.av,.bico')) im.remove()},true);
  function nrm(t){return t.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
  function combo(inp,sel,ul){
    function list(){var t=nrm(inp.value.trim());return Object.keys(T).sort().filter(function(k){return !t||nrm(T[k].n).indexOf(t)>-1||nrm(k).indexOf(t)>-1})}
    function pick(k){sel.value=k;inp.value=T[k].n;ul.hidden=true;if(sel===ta){var nx=nextOf(k);if(nx&&T[nx.opp])tb.value=nx.opp}update();if(sel===ta&&NBA.openStar)NBA.openStar(k)}
    function show(){
      var m=list(); ul.innerHTML='';
      if(!m.length){var li=document.createElement('li');li.className='mute';li.style.padding='9px 10px';li.textContent='Nie znaleziono drużyny.';ul.appendChild(li)}
      m.forEach(function(k){var li=document.createElement('li'),b=document.createElement('button');b.type='button';b.innerHTML='<span class="sgl">'+(NBA.tLogo?NBA.tLogo(k):'')+'<span></span></span><span class="mute"></span>';b.querySelector('.sgl>span:last-child').textContent=T[k].n;b.children[1].textContent=k;b.onclick=function(){pick(k)};li.appendChild(b);ul.appendChild(li)});
      ul.hidden=false;
    }
    inp.addEventListener('input',show);
    inp.addEventListener('focus',function(){inp.select();show()});
    inp.addEventListener('keydown',function(e){if(e.key==='Enter'){var m=list();if(m.length)pick(m[0]);e.preventDefault()}if(e.key==='Escape')ul.hidden=true});
    document.addEventListener('click',function(e){if(!ul.contains(e.target)&&e.target!==inp)ul.hidden=true});
  }
  function syncInputs(){if(T[ta.value])$('#qa').value=T[ta.value].n;if(T[tb.value])$('#qb').value=T[tb.value].n}
  combo($('#qa'),ta,$('#ga')); combo($('#qb'),tb,$('#gb'));
  ['#lineA','#lineB'].forEach(function(s){
    var el=$(s);
    function go(e){var r=e.target.closest('.pl,.tok'); if(r&&NBA.openPlayer) NBA.openPlayer(r.dataset.n,r.dataset.id)}
    el.addEventListener('click',go);
    el.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();go(e)}});
  });
  function ctx(a,b){
    var A=T[a], B=T[b]; if(!A||!B) return null;
    var lg=mean(Object.keys(T).map(function(k){return mean(T[k].p)}));
    function side(t){return {avgP:mean(t.p),avgO:mean(t.o),out:(t.pl||[]).filter(function(p){return p[5]===0&&p[2]>=24}).map(function(p){return nrm(p[0])})}}
    var na=nextOf(a), nb=nextOf(b), homeA=null;
    if(na&&na.opp===b) homeA=na.home; else if(nb&&nb.opp===a) homeA=!nb.home;
    return {A:side(A),B:side(B),lg:lg,homeA:homeA};
  }
  function sdOf(v){var m=mean(v);return Math.max(Math.sqrt(mean(v.map(function(x){return (x-m)*(x-m)}))),6)}
  function bestLine(exp,sd){
    var best=null;
    for(var k=-5;k<=4;k++){var L=Math.round(exp)+k+0.5, pr=1-normCdf((L-exp)/sd);
      if(pr>=0.50&&pr<=0.74&&(!best||pr>best.pr)) best={L:L,pr:pr}}
    return best;
  }
  /* oczekiwane punkty obu drużyn: atak vs obrona rywala, gospodarz +1,5, brak ważnych graczy */
  function expPts(a,b){
    var A=T[a], B=T[b], c=ctx(a,b);
    var ha=c.homeA===true?1.5:c.homeA===false?-1.5:0, oa=Math.min(2,c.A.out.length), ob=Math.min(2,c.B.out.length);
    return {A:(mean(A.p)+mean(B.o))/2+ha-2.5*oa+ob, B:(mean(B.p)+mean(A.o))/2-ha-2.5*ob+oa};
  }
  /* szansa na wygraną drużyny a: różnica punktów ~ rozkład normalny (odchylenie 11–16 pkt, jak w NBA) */
  function winProb(a,b){
    if(!ctx(a,b)) return null;
    var C=NBA.core.CFG, ex=expPts(a,b), sA=sdOf(T[a].p), sB=sdOf(T[b].p);
    var sd=Math.min(C.WIN_SD_MAX,Math.max(C.WIN_SD_MIN,Math.sqrt(sA*sA+sB*sB)));
    return Math.min(C.WIN_P_MAX,Math.max(C.WIN_P_MIN,normCdf((ex.A-ex.B)/sd)));
  }
  function fillPicks(){
    var a=ta.value, b=tb.value, A=T[a], B=T[b], body=$('#tpBody'), c=ctx(a,b); if(!c||!body) return;
    var ex=expPts(a,b), expA=ex.A, expB=ex.B;
    var sA=sdOf(A.p), sB=sdOf(B.p);
    var rows=[['Suma meczu',expA+expB,Math.sqrt(sA*sA+sB*sB)],['Punkty '+a,expA,sA],['Punkty '+b,expB,sB]].map(function(r){return {t:r[0],e:r[1],b:bestLine(r[1],r[2])}});
    rows.sort(function(x,y){return (y.b?y.b.pr:-1)-(x.b?x.b.pr:-1)});
    body.innerHTML=rows.map(function(r){
      return r.b?'<tr><td>'+eh(r.t)+'</td><td>'+r.e.toFixed(1)+'</td><td>powyżej '+r.b.L.toFixed(1)+'</td><td class="tpp">'+Math.round(r.b.pr*100)+'%</td></tr>'
        :'<tr><td>'+eh(r.t)+'</td><td>'+r.e.toFixed(1)+'</td><td colspan="2" class="mute">brak typu z wartością</td></tr>';
    }).join('');
  }
  var side1=0;
  function drawTotal(){
    var a=ta.value, b=tb.value, k=side1?b:a, tm=T[k]; if(!tm) return;
    c1.set('Suma punktów meczu ('+k+')',tm.p.map(function(x,i){return x+tm.o[i]}),(tm.pa&&tm.oa)?tm.pa.map(function(x,i){return x+tm.oa[i]}):null,tm.p.map(function(x,i){return (i+1)+'. mecz: '+x+' + '+tm.o[i]+' = '+(x+tm.o[i])}),
      {n:a+' – '+b,sub:'suma meczu · forma z meczów '+k,k:'gtot_'+k,label:'Suma punktów meczu',team:k,g:[a,b].sort().join('-')});
    $('#sw1').innerHTML='<button type="button" data-s="0" aria-pressed="'+(!side1)+'">Mecze '+eh(a)+'</button><button type="button" data-s="1" aria-pressed="'+(!!side1)+'">Mecze '+eh(b)+'</button>';
  }
  $('#sw1').onclick=function(e){var bt=e.target.closest('button'); if(!bt) return; side1=Number(bt.dataset.s); drawTotal()};
  var side=0;
  function drawTeam(){
    var a=ta.value, b=tb.value, k=side?b:a, tm=T[k]; if(!tm) return;
    $('#h2team').textContent='Punkty drużyny: '+tm.n;
    c2.set(k+' – punkty',tm.p,tm.pa||null,tm.p.map(function(x,i){return (i+1)+'. mecz: '+x+' pkt (rywal '+tm.o[i]+')'}),
      {n:tm.n||k,sub:'punkty drużyny · rywal '+(k===a?b:a),k:'tpts_'+k,label:'Punkty '+k,team:k,g:[a,b].sort().join('-')});
    $('#sw').innerHTML='<button type="button" data-s="0" aria-pressed="'+(!side)+'">'+eh(a)+'</button><button type="button" data-s="1" aria-pressed="'+(!!side)+'">'+eh(b)+'</button>';
  }
  $('#sw').onclick=function(e){var bt=e.target.closest('button'); if(!bt) return; side=Number(bt.dataset.s); drawTeam()};
  function update(){
    var a=ta.value, b=tb.value; if(a===b){b=keys.filter(function(k){return k!==a})[0];tb.value=b} syncInputs();
    var A=T[a], B=T[b]; if(!A||!B) return; setPair(a,b);
    var box=function(k,t){var rec=t.rec||[0,0]; t.rec=rec; var g=(t.rec[0]+t.rec[1])||1,w=Math.round(t.rec[0]/g*100),c=w===50?'#ffc233':w>50?'var(--hit)':'var(--miss)';
      return '<div class="tcol">'+badge(k)+'<div class="tn">'+eh(t.n||k)+'</div>'+
        '<div class="ring" style="box-shadow:0 0 20px -4px '+c+';--rc:'+c+';--p:'+w+'"><span>'+w+'%<small>winrate</small></span></div>'+
        '<span class="pill" style="--pc:'+c+';box-shadow:0 0 16px -2px '+c+'">'+t.rec[0]+'-'+t.rec[1]+'</span>'+restHtml(k)+formDots(k)+'</div>'};
    var hd=$('#head'); if(hd) hd.innerHTML=box(a,A)+'<div class="vsc"><div class="vs">VS</div>'+gameDate(a,b)+'</div>'+box(b,B);
    drawTotal(); fillPicks();
    drawTeam();
    
    renderH2H(a,b);
    lineup(a,$('#lineA'),'#la'); lineup(b,$('#lineB'),'#lb');
    if(NBA.sug) NBA.sug(a,b);
    renderNext(a); renderCmp(a,b); applyAccent(a,b);
    if(NBA.plMeta) try{NBA.plMeta()}catch(e){}
  }
  /* data najbliższego meczu tej pary (środek nagłówka) */
  function gameDate(a,b){
    var na=T[a]&&T[a].next, nb=T[b]&&T[b].next, ts=null;
    if(na&&na.opp===b&&na.ts) ts=na.ts; else if(nb&&nb.opp===a&&nb.ts) ts=nb.ts;
    if(!ts){var sc=((H&&H._schedule)||[]).filter(function(g){return (g.home===a&&g.away===b)||(g.home===b&&g.away===a)})[0]; if(sc) ts=sc.ts}
    var w=ts&&NBA.fmtWhen?NBA.fmtWhen(ts):null;
    return w?'<div class="gdate"><b>'+eh(w.time)+'</b>'+eh(w.day)+'</div>':'';
  }
  var lm=$('#tdMsg');
  function setData(t,h){T=t;H=h||{};fill(ta.value,tb.value);update()}
  function restOf(k){
    var t=T[k], n=t&&t.next; if(!n||!n.ts||!t.last) return null;
    var nd=Date.parse(NBA.core.etDate(n.ts)+'T00:00:00Z'), ld=Date.parse(t.last+'T00:00:00Z');
    if(isNaN(nd)||isNaN(ld)) return null;
    var d=Math.round((nd-ld)/864e5)-1;
    return d>=0?d:null;
  }
  function restHtml(k){var r=restOf(k); return r===null?'':(r===0?'<span class="b2b">Back-to-back</span>':'<span class="restn">Odpoczynek: '+r+' '+(r===1?'dzień':'dni')+'</span>')}
  function eh(t){return NBA.core.esc(t)}
  function renderH2H(a,b){
    var el=$('#h2h'); if(!el) return;
    var key=[a,b].sort().join('-'), hh=H[key], tp=(H._top||{})[key];
    if(!hh||!hh.length){el.innerHTML='<span class="mute">Brak danych H2H dla tej pary.</span>'; return}
    var h='<div class="g3">'+hh.map(function(g){var aw=g[2]>g[4]; return '<div class="r"><span class="mute">'+eh(g[0])+'</span><span class="num hsc"><span class="'+(aw?'w':'')+'">'+eh(g[1])+' '+g[2]+'</span><span class="hdash">–</span><span class="'+(aw?'':'w')+'">'+g[4]+' '+eh(g[3])+'</span></span><span class="mute">suma '+(g[2]+g[4])+'</span></div>'}).join('')+'</div>';
    if(tp&&tp[a]&&tp[b]){
      h+='<div class="mute" style="margin:10px 0 4px;text-align:center">Średnio punktów w tych meczach: <b style="color:var(--text)">'+a+' '+tp[a].avg+'</b> – <b style="color:var(--text)">'+tp[b].avg+' '+b+'</b> (suma '+(tp[a].avg+tp[b].avg).toFixed(1)+'). Top 3 graczy obecnych składów w tych meczach (średnie):</div>';
      h+='<table class="top3"><thead><tr><th></th><th>Punkty</th><th>Zbiórki</th><th>Asysty</th></tr></thead><tbody>';
      [a,b].forEach(function(tm){
        for(var i=0;i<3;i++){
          h+='<tr'+(i===0?' class="tm"':'')+'><td class="tn">'+(i===0?tm:'')+'</td>';
          ['pts','reb','ast'].forEach(function(k){var e=(tp[tm][k]||[])[i]; h+='<td>'+(e?'<b style="color:var(--hit);margin-right:6px">'+e[1].toFixed(1)+'</b>'+eh(e[0]):'–')+'</td>'});
          h+='</tr>';
        }
      });
      h+='</tbody></table>';
    } else {
      h+='<div class="mute avgl">Średnia suma H2H: <b style="color:var(--text)">'+(hh.reduce(function(s,g){return s+g[2]+g[4]},0)/hh.length).toFixed(1)+'</b> pkt</div>';
    }
    el.innerHTML=h;
  }
  function formDots(k){
    var t=T[k]; if(!t||!t.p) return '';
    var n=t.p.length, h='';
    for(var i=Math.max(0,n-5);i<n;i++) h+='<i class="'+(t.p[i]>t.o[i]?'':'l')+'"></i>';
    return '<div class="dots" title="Ostatnie 5 meczów (od najstarszego): zielone = wygrana">'+h+'</div>';
  }
  function courtHtml(top,k){
    var P0=NBA.P||[], ord={G:0,F:1,C:2};
    var arr=top.map(function(p){
      var f=P0.filter(function(x){return (p[6]&&String(x.id)===String(p[6]))||nrm(x.n)===nrm(p[0])})[0];
      var g=((f&&f.pos)||'F')[0]; return {p:p,g:ord[g]===undefined?1:ord[g]};
    });
    arr.sort(function(a,b){return a.g-b.g});
    var slots=[[50,80],[84,58],[16,58],[68,28],[32,24]], h='<div class="court">';
    arr.forEach(function(e,i){
      var s=slots[i], p=e.p, ini=p[0].split(' ').map(function(w){return w[0]}).slice(0,2).join('');
      h+='<div class="tok" style="left:'+s[0]+'%;top:'+s[1]+'%" role="button" tabindex="0" data-n="'+eh(p[0])+'" data-id="'+eh(p[6]||'')+'" title="Pokaż kartę gracza" aria-label="'+eh(p[0])+' – pokaż kartę gracza"><div class="av" style="background:'+col(k)+'" aria-hidden="true">'+eh(ini)+(p[6]?'<img alt="" referrerpolicy="no-referrer" src="img/players/'+eh(p[6])+'.png" data-alt="https://a.espncdn.com/i/headshots/nba/players/full/'+eh(p[6])+'.png">':'')+(injOf(p[0],p[6])?'<span class="idot'+(injOf(p[0],p[6]).s==='Out'?'':' doubt')+'"></span>':'')+'</div><span>'+eh(p[0].split(' ').filter(function(w,i,a){return i===0||!/^(jr\.?|sr\.?|ii|iii|iv)$/i.test(w)}).slice(-1)[0])+'</span></div>';
    });
    return h+'</div>';
  }
  function tstat(k){var t=T[k],p=t.p,o=t.o,w=0; p.forEach(function(x,i){if(x>o[i]) w++}); var g=(t.rec[0]+t.rec[1])||1; return {k:k,off:mean(p),def:mean(o),form:w/p.length,pct:t.rec[0]/g}}
  function renderCmp(a,b){
    var box=$('#cmpBox'); if(!box||!T[a]||!T[b]) return;
    var all=Object.keys(T).map(tstat), N=all.length;
    function pctl(key,asc){var m={}; all.slice().sort(function(x,y){return asc?x[key]-y[key]:y[key]-x[key]}).forEach(function(x,i){m[x.k]=N>1?(1-i/(N-1))*100:50}); return m}
    var po=pctl('off',false), pd=pctl('def',true);
    function axes(k){var s=tstat(k), rs=restOf(k); return [['Atak',po[k]],['Obrona',pd[k]],['Forma',s.form*100],['Winrate',s.pct*100],['Odpoczynek',rs===null?50:(rs===0?15:Math.min(100,35+rs*20))]]}
    var AX=axes(a), BX=axes(b), cx=130, cy=125, R=88, n=5, ca=col(a), cb=col(b);
    function pt(i,v){var an=-Math.PI/2+i*2*Math.PI/n; return [cx+Math.cos(an)*R*v/100, cy+Math.sin(an)*R*v/100]}
    function fmt(p){return p[0].toFixed(1)+','+p[1].toFixed(1)}
    var uid='rd'+(renderCmp.n=(renderCmp.n||0)+1);
    var svg='<svg viewBox="-30 -6 320 262" class="radar" role="img" aria-label="Radar porównania drużyn: '+eh(a)+' i '+eh(b)+'"><defs>'+
      '<radialGradient id="'+uid+'a" cx="50%" cy="50%" r="60%"><stop offset="0" stop-color="'+ca+'" stop-opacity=".08"/><stop offset="1" stop-color="'+ca+'" stop-opacity=".42"/></radialGradient>'+
      '<radialGradient id="'+uid+'b" cx="50%" cy="50%" r="60%"><stop offset="0" stop-color="'+cb+'" stop-opacity=".08"/><stop offset="1" stop-color="'+cb+'" stop-opacity=".42"/></radialGradient>'+
      '<radialGradient id="'+uid+'g"><stop offset="0" stop-color="#7c5cff" stop-opacity=".14"/><stop offset="1" stop-color="#7c5cff" stop-opacity="0"/></radialGradient></defs>';
    svg+='<circle cx="'+cx+'" cy="'+cy+'" r="'+(R+14)+'" fill="url(#'+uid+'g)"/>';
    [25,50,75,100].forEach(function(r){svg+='<polygon class="rg'+(r===100?' rg-out':'')+'" points="'+AX.map(function(e,i){return fmt(pt(i,r))}).join(' ')+'"/>'});
    AX.forEach(function(e,i){var o=pt(i,100), l=pt(i,124); svg+='<line class="rs" x1="'+cx+'" y1="'+cy+'" x2="'+o[0].toFixed(1)+'" y2="'+o[1].toFixed(1)+'"/><text class="rl" x="'+l[0].toFixed(1)+'" y="'+l[1].toFixed(1)+'" text-anchor="middle" dominant-baseline="middle">'+e[0]+'</text>'});
    function shape(X,c,g){
      var h='<polygon class="rp" points="'+X.map(function(e,i){return fmt(pt(i,e[1]))}).join(' ')+'" fill="url(#'+g+')" stroke="'+c+'"/>';
      X.forEach(function(e,i){var q=pt(i,e[1]); h+='<circle class="rv" cx="'+q[0].toFixed(1)+'" cy="'+q[1].toFixed(1)+'" r="3.4" fill="'+c+'"><title>'+e[0]+': '+Math.round(e[1])+'/100</title></circle>'});
      return h;
    }
    svg+=shape(AX,ca,uid+'a')+shape(BX,cb,uid+'b')+'</svg>';
    var A=tstat(a), B=tstat(b), LG=NBA.tLogo||function(){return ''};
    /* pojedynek: wartości po bokach, paski rosną od środka; lepsza strona podświetlona */
    function duel(label,va,vb,txt,lowerBetter,hint){
      var mx=Math.max(va,vb)||1, wa=va/mx*100, wb=vb/mx*100, win=va===vb?0:((va>vb)!==!!lowerBetter?1:2);
      return '<div class="duel" role="row"><b class="dv a'+(win===1?' win':'')+'" role="cell">'+txt(va)+'</b>'+
        '<div class="dbar" role="cell"><span class="dlab">'+label+(hint?'<small>'+hint+'</small>':'')+'</span><span class="dtrack"><i class="da" style="width:'+wa.toFixed(1)+'%"></i></span><span class="dtrack r"><i class="db" style="width:'+wb.toFixed(1)+'%"></i></span></div>'+
        '<b class="dv b'+(win===2?' win':'')+'" role="cell">'+txt(vb)+'</b></div>';
    }
    var f1=function(v){return v.toFixed(1)}, pc=function(v){return Math.round(v*100)+'%'}, wp=winProb(a,b);
    if(wp!==null){var ra=Math.round(wp*100); wp=ra/100}   /* zaokrąglone, żeby obie strony dawały 100% */
    box.style.setProperty('--ca',ca); box.style.setProperty('--cb',cb);
    box.innerHTML='<div class="cmpgrid"><div class="cmpradar">'+svg+'</div><div class="cmpside">'+
      '<div class="cmphead"><span class="ch a">'+LG(a)+'<b>'+eh((T[a]&&T[a].n)||a)+'</b></span><span class="cvs" aria-hidden="true">vs</span><span class="ch b"><b>'+eh((T[b]&&T[b].n)||b)+'</b>'+LG(b)+'</span></div>'+
      '<div class="duels" role="table" aria-label="Porównanie drużyn">'+
      (wp!==null?duel('Szansa na wygraną',wp,1-wp,pc,false,'model: atak, obrona, dom/wyjazd, kontuzje'):'')+
      duel('Atak',A.off,B.off,f1,false,'pkt zdobyte / mecz')+
      duel('Obrona',A.def,B.def,f1,true,'pkt stracone / mecz, mniej = lepiej')+
      duel('Forma',A.form,B.form,pc,false,'wygrane w ostatnich meczach')+
      duel('Winrate',A.pct,B.pct,pc,false,'procent zwycięstw w sezonie')+
      '</div></div></div>';
  }
  function applyAccent(a,b){
    var g='linear-gradient(90deg,'+col(a)+' 50%,'+col(b)+' 50%)';
    ['cardTeams','cardLineups','cmpCard'].forEach(function(id){var e=document.getElementById(id); if(e) e.style.setProperty('--acc',g)});
    var cp=document.getElementById('cardPlayer'); if(cp&&NBA.plTeam) cp.style.setProperty('--acc',col(NBA.plTeam));
    /* poświata w barwach pary drużyn: nagłówek meczu (parkiet) i tło strony */
    [document.getElementById('head'),document.body].forEach(function(e){if(e){e.style.setProperty('--ca',col(a)); e.style.setProperty('--cb',col(b))}});
  }
  function etDate(ts){return NBA.core.etDate(ts)}
  function renderNext(a){
    var box=$('#nextList'), hd=$('#nextDate'); if(!box) return;
    var SC=(H&&H._schedule)||[]; box.innerHTML='';
    if(!SC.length){hd.textContent=''; box.innerHTML='<span class="mute">Brak terminarza w danych. Pojawi się po najbliższej aktualizacji (co 30 minut).</span>'; return}
    var n=T[a]&&T[a].next, ref=(n&&n.ts)?etDate(n.ts):((n&&n.date)||SC[0].date);
    var d=new Date(ref+'T12:00:00Z'); d.setUTCDate(d.getUTCDate()+1); var tgt=d.toISOString().slice(0,10);
    var list=SC.filter(function(g){return g.date===tgt}).sort(function(x,y){return (x.ts||'').localeCompare(y.ts||'')});
    hd.textContent='Dzień po meczu drużyny '+a+': '+tgt.split('-').reverse().slice(0,2).join('.')+' (czas amerykański), godziny w Twojej strefie czasowej.';
    if(!list.length){box.innerHTML='<span class="mute">Brak meczów w terminarzu na ten dzień (dane obejmują najbliższe dni).</span>'; return}
    list.forEach(function(g){
      var bt=document.createElement('button'); bt.type='button'; bt.className='sugb';
      bt.innerHTML='<span><b></b><small></small></span><span class="sugp"></span>';
      bt.querySelector('b').textContent=g.away+' @ '+g.home;
      bt.querySelector('small').textContent=((T[g.away]&&T[g.away].n)||'')+(T[g.home]?' @ '+T[g.home].n:'');
      var t=g.ts?new Date(g.ts):null;
      bt.querySelector('.sugp').textContent=(t&&!isNaN(t))?t.toLocaleTimeString('pl-PL',{hour:'2-digit',minute:'2-digit'}):'';
      bt.onclick=function(){if(T[g.home]&&T[g.away]){ta.value=g.home;tb.value=g.away;update(); window.scrollTo({top:0,behavior:'smooth'})}};
      box.appendChild(bt);
    });
  }
  function nextOf(a){var n=T[a]&&T[a].next; if(!n) return null; if(n.label&&!n.ts) return {opp:n.opp,home:n.home,time:n.label}; var d=n.ts?new Date(n.ts):null;
    return {opp:n.opp,home:n.home,time:(d&&!isNaN(d))?d.toLocaleDateString('pl-PL',{day:'2-digit',month:'2-digit'})+' '+d.toLocaleTimeString('pl-PL',{hour:'2-digit',minute:'2-digit'}):''}}
  NBA.p2={relineup:function(){var a=ta.value,b=tb.value; lineup(a,$('#lineA'),'#la'); lineup(b,$('#lineB'),'#lb')},setData:setData,next:nextOf,ctx:ctx,col:col,colFor:col,team:function(k){return T[k]||null},nextRaw:function(k){return (T[k]&&T[k].next)||null},focus:function(a,b){b=b||(nextOf(a)||{}).opp;if(a&&T[a]){ta.value=a;if(b&&T[b])tb.value=b;update()}}};
  $('#tdBtn').onclick=function(){$('#tdFile').click()};
  $('#tdFile').onchange=function(){var f=this.files[0];if(!f)return;var r=new FileReader();
    r.onload=function(){try{var d=JSON.parse(r.result);if(!d.teams)throw 0;setData(d.teams,d.h2h);lm.textContent='Wczytano drużyn: '+Object.keys(d.teams).length+'.';try{localStorage.setItem('tdetail',r.result)}catch(e){}}catch(e){lm.textContent='Nieprawidłowy plik teams_detail.json.'}};
    r.readAsText(f)};
  try{var sv=localStorage.getItem('tdetail');if(sv){var d0=JSON.parse(sv); if(d0&&d0.teams&&typeof d0.teams==='object'&&Object.keys(d0.teams).length){T=d0.teams;H=d0.h2h||{};fill('LAL','MIL')}}}catch(e){}
  ta.onchange=update; tb.onchange=update; update();
})();
/* ===== zwijane karty (tylko telefon) ===== */
(function(){
  var NBA=window.NBA=window.NBA||{};
  var IDS=['topCard','cmpCard','cardLineups','slipCard','valueCard','liveCard'], DEF=['topCard','cmpCard','cardLineups'], st=null;
  try{st=JSON.parse(localStorage.getItem('collapsed'))}catch(e){}
  if(!Array.isArray(st)) st=DEF.slice();
  function save(){try{localStorage.setItem('collapsed',JSON.stringify(st))}catch(e){}}
  function setC(card,c){
    card.classList.toggle('collapsed',c);
    var b=card.querySelector(':scope>.colb'); if(b){b.setAttribute('aria-expanded',String(!c)); b.setAttribute('aria-label',c?'Rozwiń kartę':'Zwiń kartę')}
    var i=st.indexOf(card.id); if(c&&i<0) st.push(card.id); if(!c&&i>-1) st.splice(i,1); save();
  }
  IDS.forEach(function(id){
    var card=document.getElementById(id); if(!card) return;
    var b=document.createElement('button'); b.type='button'; b.className='colb'; b.innerHTML='<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>';
    card.insertBefore(b,card.firstChild);
    b.addEventListener('click',function(e){e.stopPropagation(); setC(card,!card.classList.contains('collapsed'))});
    var h=card.querySelector(':scope>h2'); if(h) h.addEventListener('click',function(){if(window.matchMedia('(max-width:640px)').matches) setC(card,!card.classList.contains('collapsed'))});
    card.classList.toggle('collapsed',st.indexOf(id)>-1); b.setAttribute('aria-expanded',String(st.indexOf(id)<0));
  });
  NBA.expandCard=function(card){if(card&&card.classList.contains('collapsed')) setC(card,false)};
})();
</script>
<nav class="bnav" aria-label="Skróty"><button type="button" data-go="cardPlayer">Gracz</button><button type="button" data-go="cardTeams">Mecz</button><button type="button" data-go="cardLineups">Składy</button><button type="button" data-go="valueCard">Value</button><button type="button" data-go="slipCard">Kupon</button><button type="button" data-go="liveCard">Dziś</button></nav>
</body>
</html>
