"""Run with Python 3: python PlotTwist.py"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import random
import secrets
import threading
from urllib.parse import urlsplit, parse_qs

PROMPTS = [
    "You can read minds", "You can teleport anywhere", "You never need to sleep",
    "You get free pizza for life", "You can talk to animals",
    "You can pause time",
    "You can undo any awkward conversation",
    "You get paid to nap",
    "You can summon any snack out of thin air",
    "You always find a parking spot right up front",
    "You inherit a castle with a working ball pit",
    "You can mute anyone in real life",
    "You get one wish every time you sneeze",
    "You can win any argument with one sentence",
    "You can fast-forward through any meeting",
    "You can make any outfit look expensive",
    "You can open any door by complimenting it",
    "You can call in sick to any social obligation",
    "Your pet can cover your shift",
    "You get a personal chef who knows your exact craving",
    "You can replay any day like a video game level",
    "You can turn loose change into rent money",
    "You can summon a marching band to celebrate anything",
    "You can make any line at the store disappear",
    "You can travel anywhere for the price of a vending-machine soda",
]
RAUNCHY_PROMPTS = [
    "You can flirt without ever embarrassing yourself",
    "Your ex pays you a dollar every time they think about you",
    "You can turn any awkward silence into sexual tension",
    "You have a perfect ass in every pair of jeans",
    "You can delete one drunk text from everyone's memory",
]
TWISTS = [
    "someone is microwaving fish", "a goose is chasing you",
    "your grandma is live-streaming", "everyone is dressed as a wizard",
    "a toddler is in charge", "your ex is giving a TED Talk",
    "the floor is covered in pudding", "your shoes are screaming",
    "a clown is doing your taxes", "a raccoon is grading your performance",
    "your doorbell is playing jazz", "your boss is wearing a horse mask",
    "a man named Greg is taking minutes",
    "your dentist is holding a press conference",
    "the only witness is a parrot with a grudge",
    "your entire search history is being sung by a choir",
    "your landlord is judging from a lifeguard chair",
    "a goose in a little vest is asking to see your receipt",
    "every nearby printer is printing your least flattering selfie",
    "your mom is asking the group chat what that emoji means",
    "a substitute teacher is calling roll at the worst possible moment",
    "your skeleton is doing an unskippable tutorial",
    "the ceiling fan is swinging a single wet sock",
    "a marching band is practicing the same four notes",
    "your childhood imaginary friend is asking for back pay",
    "a raccoon in a name tag is measuring you for a uniform",
    "your ex is eating corn on the cob directly into a microphone",
    "a certified mime is reading you your rights",
    "your reflection is making air quotes",
    "someone is trying to open a family-size bag of chips quietly",
    "the nearest baby is maintaining aggressive eye contact",
    "a local news crew is reporting live from your bathroom",
    "your grandma is telling the waiter you are single",
    "the whole room is trying to guess what you smell like",
    "a horse is waiting for you to finish its performance review",
    "a DJ is playing your voicemail at a wedding",
    "the bartender is asking for a second form of emotional ID",
    "your socks are filing for joint custody of your feet",
    "the fire alarm is playing a kazoo solo",
    "a chicken in a sash is announcing the results",
    "your phone is autocorrecting every name to Meatball",
    "the mayor is stuck in a revolving door",
    "your group chat is taking a vote on your outfit",
    "someone is blowing out birthday candles with a leaf blower",
    "your neighbor is pressure-washing a single grape",
    "every doorbell in town is ringing in alphabetical order",
    "the grocery store intercom is reading your grocery list like a eulogy",
    "a guy in a hot dog suit is asking if you have a minute to talk",
    "the person behind you is peeling a hard-boiled egg with car keys",
    "a mall Santa is calling you by your full legal name",
    "your air fryer is asking for a tip",
    "a pelican is holding your car keys hostage",
    "a magician is walking you through the terms and conditions",
    "a child with a clipboard is grading your apology",
    "everyone in earshot is chanting the Wi-Fi password",
    "a ventriloquist dummy is asking to speak privately",
    "a person in scuba gear is waiting for you to scoot over",
    "a drive-through speaker is repeating your last bad decision",
    "a librarian is stamping overdue on your forehead",
    "your GPS is announcing how long you spent at the buffet",
]
RAUNCHY_TWISTS = [
    "a sex toy in your carry-on is vibrating to the TSA agent's ringtone",
    "your safe word is also the name of the restaurant's soup of the day",
    "your HOA is asking you to put the sex swing behind a privacy fence",
    "your ex is giving your new date an exit interview",
    "the hotel headboard is hitting the wall in Morse code",
    "someone is asking if the handcuffs are dishwasher-safe",
    "your booty call is asking if you validate parking",
    "your roommate is asking you to keep the dirty talk below the legal decibel limit",
    "the group chat is reading your thirst texts like courtroom evidence",
    "your date's ass is making the leather booth sound like a whoopee cushion",
    "your underwear is stuck to the back of your date's coat",
    "the hot bartender is asking who ordered the pitcher of Sex on the Beach with a side of ranch",
    "your date is rating your dirty talk on a ten-point scale",
    "your landlord is calling the condom on the smoke detector an unauthorized renovation",
    "the person you're flirting with is eating a hard-boiled egg between kisses",
]
CONNECTORS = [
    ", but ", " only when ", " as long as ",
    " unless ", " even though ", " because ", " until ",
    " every time ", ", which is awkward because ",
    ", and the catch is that ",
]
ROUNDS_PER_GAME = 5
rooms = {}
lock = threading.Lock()


def view(room, token):
    players = room["players"]
    phase = room["phase"]
    player = players.get(token)
    entries = room["entries"]
    return dict(
        phase=phase, raunchy=room["raunchy"], host=token == room["host"], playing=player is not None,
        solo=bool(room["bots"]), round=room["round"],
        players=[dict(name=p["name"], score=p["score"]) for p in players.values()],
        prompt=room["prompts"][room["round"] - 1] if room["round"] else "",
        total_rounds=len(room["prompts"]), hand=player["hand"] if player else [],
        connectors=CONNECTORS if player and phase == "pick" else [],
        submitted=len(room["plays"]), locked=token in room["plays"],
        voted=token in room["votes"], vote_count=len(room["votes"]),
        entries=[
            dict(id=i, text=line, own=owner == token,
                 **(dict(name=players[owner]["name"], points=list(room["votes"].values()).count(i))
                    if phase in ("scores", "finished") else {}))
            for i, (owner, line) in enumerate(entries)
            if phase != "reveal" or i < room["shown"]
        ],
    )


def submit_play(room, token, card, connector):
    players = room["players"]
    hand = players[token]["hand"]
    twist = hand.pop(card)
    hand.append(random.choice([item for item in room["twists"] if item not in hand and item != twist]))
    room["plays"][token] = room["prompts"][room["round"] - 1] + CONNECTORS[connector] + twist + "."
    if len(room["plays"]) == len(players):
        room["entries"] = list(room["plays"].items())
        random.shuffle(room["entries"])
        room["phase"] = "reveal"


def start_round(room):
    room.update(phase="pick", round=room["round"] + 1, plays={}, votes={}, entries=[], shown=0)
    for bot in room["bots"]:
        hand = room["players"][bot]["hand"]
        submit_play(room, bot, random.randrange(len(hand)), random.randrange(len(CONNECTORS)))


def set_deck(room, raunchy):
    room["raunchy"] = raunchy
    room["twists"] = TWISTS + RAUNCHY_TWISTS if raunchy else TWISTS
    prompts = PROMPTS + RAUNCHY_PROMPTS if raunchy else PROMPTS
    room["prompts"] = random.sample(prompts, ROUNDS_PER_GAME)
    for player in room["players"].values():
        player["hand"] = random.sample(room["twists"], 6)


def change(data):
    action = data.get("action")
    if action in ("host", "solo"):
        code = secrets.token_hex(3).upper()
        while code in rooms:
            code = secrets.token_hex(3).upper()
        token = secrets.token_urlsafe(24)
        room = rooms[code] = dict(host=token, players={}, phase="lobby", round=0,
                           entries=[], plays={}, votes={}, shown=0, bots=[])
        set_deck(room, data.get("raunchy", True) is True)
        if action == "solo":
            room["bots"] = [secrets.token_urlsafe(24) for _ in range(2)]
            for seat, name in zip([token, *room["bots"]], ["You", "Twist Bot 1", "Twist Bot 2"]):
                room["players"][seat] = dict(name=name, score=0, hand=random.sample(room["twists"], 6))
            start_round(room)
        return dict(code=code, token=token)
    code = str(data.get("code", "")).strip().upper()
    room = rooms.get(code)
    if room is None:
        raise ValueError("Room code not found.")
    phase, players = room["phase"], room["players"]
    token = data.get("token")
    if action == "join":
        name = str(data.get("name", "")).strip()
        if phase != "lobby" or len(players) >= 12:
            raise ValueError("This room is already playing or is full.")
        if not 1 <= len(name) <= 20 or any(p["name"].casefold() == name.casefold() for p in players.values()):
            raise ValueError("Enter a unique nickname of up to 20 characters.")
        token = secrets.token_urlsafe(24)
        players[token] = dict(name=name, score=0, hand=random.sample(room["twists"], 6))
        return dict(code=code, token=token)
    if token != room["host"] and token not in players:
        raise ValueError("Join the room first.")
    if action in ("deck", "close"):
        if token != room["host"]:
            raise ValueError("Only the host can use this option.")
        if action == "close":
            del rooms[code]
            return dict(closed=True)
        if phase != "lobby":
            raise ValueError("Set the deck before starting a game.")
        raunchy = data.get("raunchy") is True
        if raunchy != room["raunchy"]:
            set_deck(room, raunchy)
        return view(room, token)
    if action == "next" and token == room["host"]:
        if "shown" in data and (phase != "reveal" or data.get("round") != room["round"]
                                or data["shown"] != room["shown"]):
            return view(room, token)
        if phase == "lobby" and len(players) < 3:
            raise ValueError("At least three players need to join.")
        if phase in ("lobby", "scores"):
            if room["round"] == len(room["prompts"]):
                room["phase"] = "finished"
            else:
                start_round(room)
        elif phase == "reveal":
            if "shown" not in data:
                return view(room, token)
            if room["shown"] == len(room["entries"]):
                room["phase"] = "vote"
                for bot in room["bots"]:
                    options = [i for i, (owner, _) in enumerate(room["entries"]) if owner != bot]
                    room["votes"][bot] = random.choice(options)
            else:
                room["shown"] += 1
        else:
            raise ValueError("Wait for the current phase to end.")
    elif action == "play" and phase == "pick" and token in players and token not in room["plays"]:
        hand = players[token]["hand"]
        card, connector = data.get("card"), data.get("connector")
        if type(card) is not int or not 0 <= card < len(hand) or type(connector) is not int or not 0 <= connector < len(CONNECTORS):
            raise ValueError("Choose a connector and a chaos card.")
        submit_play(room, token, card, connector)
    elif action == "vote" and phase == "vote" and token in players and token not in room["votes"]:
        entry = data.get("entry")
        if type(entry) is not int or not 0 <= entry < len(room["entries"]):
            raise ValueError("Choose an answer.")
        owner = room["entries"][entry][0]
        if owner == token:
            raise ValueError("Choose another player's answer.")
        room["votes"][token] = entry
        if len(room["votes"]) == len(players):
            for pick in room["votes"].values():
                players[room["entries"][pick][0]]["score"] += 1
            room["phase"] = "scores"
    else:
        raise ValueError("That action is unavailable right now.")
    return view(room, token)


PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Plot Twist</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#17122c;color:#fff6e7;font:18px system-ui}
main{max-width:760px;margin:auto;padding:clamp(20px,6vw,54px)}h1{font-size:clamp(54px,12vw,106px);line-height:.87;margin:24px 0 32px;color:#ffd76d;letter-spacing:-.075em}
h2{font-size:clamp(25px,5vw,44px);line-height:1.1}button,input{font:inherit;padding:12px;border-radius:9px;margin:4px 0;max-width:100%}
button{background:#ffd76d;border:2px solid #ffd76d;color:#211631;cursor:pointer;font-weight:700}
button:disabled{opacity:.5;cursor:default}.option{background:#31244d;color:#fff6e7;border-color:#6a5889;text-align:left}
.option[aria-pressed=true]{background:#e6c7ff;color:#211631}input{display:block;background:#fff6e7;color:#211631;border:0}
section{background:#251b3d;border:1px solid #604b83;border-radius:14px;padding:20px;margin:12px 0}
.grid{display:grid;grid-template-columns:minmax(110px,1fr) minmax(130px,2fr);gap:10px}.grid button{display:block;width:100%}
#error{color:#ffb8bd}p{overflow-wrap:anywhere}
.reveal-stage { perspective: 1100px; margin-block: clamp(20px, 5vw, 48px); }
.reveal-card { display: grid; transform-style: preserve-3d; }
.reveal-card.is-flipping { animation: reveal-flip 520ms ease-in-out both; }
.reveal-face {
  grid-area: 1 / 1;
  min-height: clamp(220px, 46vh, 420px);
  display: grid;
  place-content: center;
  text-align: center;
  padding: clamp(22px, 6vw, 64px);
  border: 2px solid #ad88e7;
  border-radius: 24px;
  backface-visibility: hidden;
  overflow-wrap: anywhere;
}
.reveal-back {
  transform: rotateY(180deg);
  background: repeating-linear-gradient(135deg, #291a48 0 16px, #36215b 16px 32px);
  color: #ffd76d;
  font-size: clamp(28px, 6vw, 60px);
  font-weight: 900;
}
.reveal-answer {
  background: #fff6e7;
  border-color: #ffd76d;
  color: #211631;
  font-size: clamp(26px, 5vw, 52px);
  font-weight: 800;
  line-height: 1.12;
  box-shadow: 0 16px 40px #0b071766;
}
@keyframes reveal-flip {
  from { transform: rotateY(180deg); }
  to { transform: rotateY(0deg); }
}
@media (prefers-reduced-motion: reduce) {
  .reveal-card.is-flipping { animation: none; }
}
.submission-stack {
  display: grid;
  place-items: center;
  min-height: clamp(150px, 30vh, 260px);
  margin-block: 18px;
  border-radius: 24px;
  background: radial-gradient(ellipse, #472d69, #251b3d 75%);
  overflow: hidden;
}
.stack-card {
  grid-area: 1 / 1;
  display: grid;
  place-items: center;
  width: clamp(110px, 25vw, 180px);
  aspect-ratio: 3 / 2;
  border: 2px solid #ad88e7;
  border-radius: 12px;
  background: repeating-linear-gradient(135deg, #291a48 0 12px, #36215b 12px 24px);
  color: #ffd76d;
  font-weight: 900;
  box-shadow: 0 4px 10px #10091f88;
  transform: translate(var(--x), var(--y)) rotate(var(--tilt));
}
.stack-card.is-landing { animation: card-land 360ms ease-out var(--delay) backwards; }
@keyframes card-land {
  from { opacity: 0; transform: translate(calc(var(--x) + 75px), calc(var(--y) - 55px)) rotate(22deg) scale(1.08); }
}
.submission-stack.is-gathering .stack-card {
  animation: gather-cards 430ms cubic-bezier(.2,.75,.3,1) 450ms forwards;
}
.submission-stack.is-gathering .stack-card.is-landing {
  animation: card-land 360ms ease-out var(--delay) backwards,
             gather-cards 430ms cubic-bezier(.2,.75,.3,1) 450ms forwards;
}
@keyframes gather-cards {
  to { transform: translate(0, var(--depth)) rotate(0deg); }
}
@media (prefers-reduced-motion: reduce) {
  .stack-card.is-landing,
  .submission-stack.is-gathering .stack-card,
  .submission-stack.is-gathering .stack-card.is-landing { animation: none; }
  .submission-stack.is-gathering .stack-card { transform: translate(0, var(--depth)); }
}

:root { color-scheme: dark; --ink:#140e22; --gold:#ffdd68; --mint:#9ef5ce; --paper:#fff8e8; }
body {
  min-height: 100vh;
  color: var(--paper);
  background:
    radial-gradient(ellipse at 50% -20%, #7045a2 0, transparent 58%),
    repeating-linear-gradient(125deg, transparent 0 30px, #fff1 31px 32px, transparent 33px 60px),
    #1c1230;
}
main { max-width: 1040px; padding-block: clamp(24px, 5vh, 60px); }
h1 {
  width: fit-content; margin: 0 auto 32px; padding: .18em .34em .23em;
  border: 3px solid var(--ink); color: var(--ink); background: var(--gold);
  box-shadow: 8px 8px 0 var(--ink), 11px 11px 0 #ff83a2;
  font-size: clamp(44px, 10vw, 94px); line-height: .95; letter-spacing: -.06em;
  font-weight: 950; text-transform: uppercase; transform: rotate(-3deg);
}
#game { background: #25193ddb; border: 2px solid #a781d5; border-radius: 24px;
  padding: clamp(14px, 3.5vw, 40px); box-shadow: 0 14px 0 #100a1bb3; }
#game[data-phase="reveal"] { background: #201334; }
h2 { letter-spacing: -.035em; }
button, select, input { max-width: 100%; }
button { min-height: 44px; margin: 4px 6px 6px 0; box-shadow: 0 3px 0 #100a1b; }
button:focus-visible, input:focus-visible, select:focus-visible { outline: 3px solid var(--mint); outline-offset: 3px; }
button.option[aria-pressed=true] { background: var(--mint); border-color: var(--mint); color: var(--ink); }
.menu-actions, .join-fields, .player-roster { display: flex; flex-wrap: wrap; gap: 8px 16px; align-items: end; }
.join-fields { margin-top: 20px; padding-top: 16px; border-top: 1px solid #a781d5; }
.join-fields label { flex: 1 1 160px; min-width: 0; }
.join-fields input { width: 100%; }
.player-roster { padding: 0; list-style: none; }
.player-roster li { padding: 8px 13px; border: 1px solid #bd9bea; border-radius: 7px; background: #3c2a58; overflow-wrap: anywhere; }
.room-code { display: block; color: var(--mint); font: 900 clamp(32px, 10vw, 72px)/1.2 ui-monospace, monospace; letter-spacing: .1em; overflow-wrap: anywhere; }
.reveal-answer { background: var(--paper); color: var(--ink); border: 4px solid var(--gold); }
.reveal-back, .stack-card {
  background: repeating-linear-gradient(135deg, #331d55 0 12px, #4a236d 12px 24px);
  border-color: #ff83a2; letter-spacing: .06em; text-transform: uppercase;
}
@media (max-width: 520px) {
  .grid { grid-template-columns: 1fr; }
  .grid section { padding: 12px; }
  .menu-actions button { flex-grow: 1; }
}
</style>
<main><h1>Plot Twist</h1><div id="game"></div><p id="error" role="alert"></p></main>
<script>
const game = document.querySelector('#game');
const error = document.querySelector('#error');
let session = JSON.parse(sessionStorage.getItem('plot-twist') || 'null');
let state, snapshot, card, connector, busy = false, refreshing = false, actionGeneration = 0;
function add(tag, text, parent = game) {
  const node = document.createElement(tag);
  node.textContent = text;
  parent.append(node);
  return node;
}
function button(label, click, parent = game) {
  const node = add('button', label, parent);
  node.type = 'button';
  node.onclick = click;
  return node;
}
async function request(action, fields = {}) {
  if (busy) return;
  busy = true;
  actionGeneration += 1;
  try {
    const response = await fetch('/api', {method:'POST',headers:{'Content-Type':'application/json'},
      signal:AbortSignal.timeout(8000),
      body:JSON.stringify({...session, ...fields, action})});
    const result = await response.json();
    if (!response.ok) throw Error(result.error);
    if (result.closed) {
      globalThis.speechSynthesis?.cancel();
      sessionStorage.removeItem('plot-twist');
      session = state = snapshot = card = connector = undefined;
      settingsOpen = false;
      render();
    } else if (result.token) {
      settingsOpen = false;
      state = snapshot = card = connector = undefined;
      stackedRound = stackedCount = 0;
      session = result;
      sessionStorage.setItem('plot-twist', JSON.stringify(session));
      render();
    } else update(result);
    error.textContent = '';
  } catch (failure) { error.textContent = failure.message; }
  finally { busy = false; refresh(); }
}
let audio, soundEnabled = false;
const cues = {
  pick: [392, 523],
  reveal: [220, 660],
  vote: [440, 554, 659],
  scores: [523, 659, 784],
  finished: [392, 523, 659, 784, 1047],
};
function playCue(cue) {
  if (!soundEnabled || audio?.state !== 'running' || !cues[cue]) return;
  const now = audio.currentTime;
  cues[cue].forEach((pitch, index) => {
    const start = now + index * 0.095;
    const tone = audio.createOscillator();
    const volume = audio.createGain();
    tone.type = 'triangle';
    tone.frequency.value = pitch;
    volume.gain.setValueAtTime(0, start);
    volume.gain.linearRampToValueAtTime(0.09, start + 0.012);
    volume.gain.exponentialRampToValueAtTime(0.001, start + 0.17);
    tone.connect(volume);
    volume.connect(audio.destination);
    tone.start(start);
    tone.stop(start + 0.18);
  });
}
async function toggleSound() {
  if (soundEnabled) {
    soundEnabled = false;
    window.speechSynthesis?.cancel();
  } else {
    try {
      audio ??= new AudioContext();
      await audio.resume();
      soundEnabled = audio.state === 'running';
      playCue('pick');
    } catch {
      error.textContent = 'Could not enable sound in this browser.';
    }
  }
  render();
}
const speech = globalThis.speechSynthesis;
const previewLine = 'You can mute anyone in real life, but your dentist is holding a press conference.';
let preferredVoice = localStorage.getItem('plot-twist-voice') || '';

function voiceOptions() {
  const voices = speech?.getVoices() ?? [];
  const english = voices.filter(voice => /^en(?:[-_]|$)/i.test(voice.lang));
  return english.length ? english : voices;
}

function narration(text, prompt = '') {
  const voices = voiceOptions();
  const voice = voices.find(item => item.voiceURI === preferredVoice)
    ?? voices.find(item => /natural|neural|enhanced|premium/i.test(item.name))
    ?? voices.find(item => item.default) ?? voices[0];
  const withPause = prompt && text.startsWith(prompt + ', but ')
    ? prompt + '… but ' + text.slice(prompt.length + 6)
    : text;
  const line = new SpeechSynthesisUtterance(withPause);
  if (voice) line.voice = voice;
  line.lang = voice?.lang ?? 'en-US';
  line.rate = 0.95;
  return line;
}

function showVoiceControls(parent) {
  if (!speech || !globalThis.SpeechSynthesisUtterance) return;
  const label = add('label', 'Narrator ', parent);
  const select = add('select', '', label);
  select.id = 'narrator-voice';
  fillVoicePicker(select);
  select.onchange = () => {
    preferredVoice = select.value;
    localStorage.setItem('plot-twist-voice', preferredVoice);
  };
  button('Preview voice', () => {
    speech.cancel();
    speech.speak(narration(previewLine, 'You can mute anyone in real life'));
  }, label);
}

function fillVoicePicker(select) {
  select.replaceChildren();
  add('option', 'Automatic', select).value = '';
  for (const voice of voiceOptions()) {
    add('option', voice.name + ' (' + voice.lang + ')', select).value = voice.voiceURI;
  }
  select.value = voiceOptions().some(voice => voice.voiceURI === preferredVoice)
    ? preferredVoice : '';
}

speech?.addEventListener('voiceschanged', () => {
  const select = document.querySelector('#narrator-voice');
  if (select) fillVoicePicker(select);
});
function playShuffle() {
  if (!soundEnabled || audio?.state !== 'running') return;
  const duration = 0.44;
  const buffer = audio.createBuffer(1, Math.ceil(audio.sampleRate * duration), audio.sampleRate);
  const samples = buffer.getChannelData(0);
  for (let index = 0; index < samples.length; index++) {
    const time = index / audio.sampleRate;
    const flick = Math.exp(-95 * (time % 0.048));
    samples[index] = (Math.random() * 2 - 1) * flick * (1 - time / duration) * 0.23;
  }
  const source = audio.createBufferSource();
  const filter = audio.createBiquadFilter();
  filter.type = 'bandpass';
  filter.frequency.value = 1600;
  filter.Q.value = 0.65;
  source.buffer = buffer;
  source.connect(filter);
  filter.connect(audio.destination);
  source.start();
}
let revealSequence = 0;
function continueReveal(previous, current) {
  if (!current.host || current.phase !== 'reveal') return;
  const shown = current.entries.length;
  if (previous?.phase === 'reveal' && previous.round === current.round &&
      previous.entries.length === shown) return;

  const sequence = ++revealSequence;
  const stillCurrent = () => sequence === revealSequence && state?.host &&
    state.phase === 'reveal' && state.round === current.round &&
    state.entries.length === shown;
  const advance = async () => {
    if (!stillCurrent()) return;
    await request('next', {round: current.round, shown});
    if (stillCurrent()) setTimeout(advance, 1200);
  };
  if (shown === 0) {
    setTimeout(() => {
      if (stillCurrent()) playShuffle();
    }, 450);
    setTimeout(advance, 1500);
    return;
  }

  const line = current.entries[shown - 1].text;
  const readingTime = Math.max(3000, line.split(/ +/).length * 380);
  if (!soundEnabled || !window.speechSynthesis || !window.SpeechSynthesisUtterance) {
    setTimeout(advance, readingTime);
    return;
  }

  let done = false;
  const finish = () => {
    if (done) return;
    done = true;
    clearTimeout(watchdog);
    setTimeout(advance, 850);
  };
  const watchdog = setTimeout(() => {
    finish();
    window.speechSynthesis.cancel();
  }, Math.max(12000, readingTime * 2));
  try {
    window.speechSynthesis.cancel();
    const answer = narration(line, current.prompt);
    answer.onend = finish;
    answer.onerror = () => setTimeout(finish, readingTime);
    const flipDelay = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 520;
    setTimeout(() => {
      if (!stillCurrent() || done) return;
      if (!soundEnabled) {
        setTimeout(finish, readingTime);
        return;
      }
      try {
        window.speechSynthesis.speak(answer);
      } catch {
        setTimeout(finish, readingTime);
      }
    }, flipDelay);
  } catch {
    setTimeout(finish, readingTime);
  }
}
function update(result) {
  const next = JSON.stringify(result);
  if (snapshot === next) return;
  if (state?.round !== result.round) card = connector = undefined;
  if (result.host && state) {
    if (result.phase === 'reveal' && result.entries.length > (state.phase === 'reveal' ? state.entries.length : 0)) {
      playCue('reveal');
    } else if (state.phase !== result.phase || state.round !== result.round) {
      if (result.phase !== 'reveal') playCue(result.phase);
    }
  }
  const previous = state;
  snapshot = next;
  state = result;
  render();
  continueReveal(previous, result);
}
async function refresh() {
  if (!session || busy || refreshing) return;
  refreshing = true;
  const generation = actionGeneration;
  try {
    const response = await fetch('/api?' + new URLSearchParams(session), {
      cache:'no-store', signal:AbortSignal.timeout(8000)
    });
    const result = await response.json();
    if (generation !== actionGeneration) return;
    if (response.status === 404 && result.error === 'Room session expired. Join again in a new tab.') {
      sessionStorage.removeItem('plot-twist');
      session = state = snapshot = undefined;
      render();
      error.textContent = 'This room has closed or expired.';
      return;
    }
    if (!response.ok) throw Error(result.error);
    if (error.dataset.reconnecting) error.textContent = '';
    delete error.dataset.reconnecting;
    update(result);
  } catch (failure) {
    if (generation !== actionGeneration) return;
    error.dataset.reconnecting = 'true';
    error.textContent = 'Connection interrupted. Reconnecting to your room…';
  } finally {
    refreshing = false;
  }
}
let stackedRound = 0, stackedCount = 0;
function renderSubmissionStack(gathering = false) {
  if (stackedRound !== state.round) {
    stackedRound = state.round;
    stackedCount = 0;
  }
  const pile = add('div', '');
  pile.className = gathering ? 'submission-stack is-gathering' : 'submission-stack';
  pile.setAttribute('aria-hidden', 'true');
  for (let index = 0; index < state.submitted; index++) {
    const card = add('div', 'Plot Twist', pile);
    card.className = index >= stackedCount ? 'stack-card is-landing' : 'stack-card';
    card.style.setProperty('--x', (index * 5 - 22) + 'px');
    card.style.setProperty('--y', (index * 3 - 15) + 'px');
    card.style.setProperty('--tilt', (index % 2 ? 6 : -6) + 'deg');
    card.style.setProperty('--delay', Math.min(80, Math.max(0, index - stackedCount) * 65) + 'ms');
    card.style.setProperty('--depth', (index - state.submitted + 1) + 'px');
  }
  stackedCount = state.submitted;
}
let settingsOpen = false;
let raunchyPreference = localStorage.getItem('plot-twist-raunchy') !== 'false';
function showSettings() {
  const toggle = button(settingsOpen ? 'Close settings' : 'Settings', () => {
    settingsOpen = !settingsOpen;
    render();
  });
  toggle.setAttribute('aria-expanded', String(settingsOpen));
  if (!settingsOpen) return;

  const panel = add('section', '');
  button(soundEnabled ? 'Mute sound' : 'Enable sound', toggleSound, panel);
  showVoiceControls(panel);
  const label = add('label', 'Raunchy cards ', panel);
  const option = add('input', '', label);
  option.type = 'checkbox';
  option.style.display = 'inline-block';
  option.checked = state?.raunchy ?? raunchyPreference;
  option.disabled = Boolean(state && state.phase !== 'lobby');
  option.onchange = () => {
    raunchyPreference = option.checked;
    localStorage.setItem('plot-twist-raunchy', String(raunchyPreference));
    if (state) request('deck', {raunchy: raunchyPreference}).then(() => render());
  };
  if (option.disabled) add('p', 'Set the deck before starting a game.', panel);
}
function render() {
  game.replaceChildren();
  game.dataset.phase = state?.phase ?? "menu";
  if (session && !state) {
    add('p', 'Reconnecting to room ' + session.code + '…');
    return;
  }
  if (!session) {
    showSettings();
    const actions = add('div', '');
    actions.className = 'menu-actions';
    button('Play Solo', () => request('solo', {raunchy: raunchyPreference}), actions);
    button('Host Game', () => request('host', {raunchy: raunchyPreference}), actions);
    const form = add('form', '', game);
    form.className = 'join-fields';
    for (const label of ['Room code', 'Nickname']) {
      const field = add('label', label, form);
      const input = add('input', '', field);
      input.required = true;
      input.name = label;
      input.maxLength = label === 'Room code' ? 6 : 20;
    }
    add('button', 'Join Game', form);
    form.onsubmit = event => {
      event.preventDefault();
      request('join', {code:form.elements['Room code'].value, name:form.elements.Nickname.value});
    };
    return;
  }
  if (state.host && state.phase === 'lobby') showSettings();
  if (state.host && state.phase !== 'lobby') {
    const finished = state.phase === 'finished';
    button(finished ? 'Back to menu' : 'End Game', () => {
      if (finished || confirm('End this game and return to the menu?')) request('close');
    });
  }
  add('p', (state.solo ? 'Solo game' : 'Room ' + session.code) + (state.round ? ' · Round ' + state.round + ' of ' + state.total_rounds : ''));
  if (state.phase === 'lobby') {
    add('h2', 'Players');
    const roster = add('ul', '');
    roster.className = 'player-roster';
    state.players.forEach(player => add('li', player.name, roster));
    if (state.host) {
      add('p', 'Have friends open this address on their phones and enter the room code.');
      add('p', location.origin);
      add('strong', session.code).className = 'room-code';
      button('Back to menu', () => {
        if (!state.players.length || confirm('Close this lobby and return to the menu?')) request('close');
      });
      button('Start game', () => request('next')).disabled = state.players.length < 3;
    }
    return;
  }
  if (!['reveal', 'finished'].includes(state.phase)) add('h2', state.prompt);
  if (state.phase === 'pick') {
    add('p', state.submitted + ' of ' + state.players.length + ' locked in');
    if (state.host) renderSubmissionStack();
    if (!state.playing || state.locked) return;
    const grid = add('div', '');
    grid.className = 'grid';
    function choices(title, labels, selected, select) {
      const group = add('section', '', grid);
      add('strong', title, group);
      labels.forEach((label, index) => {
        const item = button(label, () => {select(index);render();}, group);
        item.className = 'option';
        item.setAttribute('aria-pressed', selected === index);
      });
    }
    const connectorLabels = state.connectors.map(joiner => {
      const label = joiner.replace(/^,? +/, '').trimEnd();
      return label[0].toUpperCase() + label.slice(1);
    });
    choices('Connector', connectorLabels, connector, index => connector = index);
    choices('Chaos card', state.hand, card, index => card = index);
    if (connector !== undefined && card !== undefined)
      add('p', state.prompt + state.connectors[connector] + state.hand[card] + '.');
    button('Lock in', () => request('play', {card, connector})).disabled = card === undefined || connector === undefined;
    return;
  }
  if (state.phase === 'vote') add('p', state.vote_count + ' of ' + state.players.length + ' voted');
  if (state.phase === 'reveal') {
    const answer = state.entries.at(-1);
    if (!answer) {
      add('h2', 'All cards are in');
      renderSubmissionStack(true);
      return;
    }
    const stage = add('div', '');
    stage.className = 'reveal-stage';
    const card = add('div', '', stage);
    card.className = 'reveal-card is-flipping';
    const back = add('div', 'Plot Twist', card);
    back.className = 'reveal-face reveal-back';
    back.setAttribute('aria-hidden', 'true');
    const face = add('div', answer.text, card);
    face.className = 'reveal-face reveal-answer';
    return;
  }
  if (state.phase !== 'finished') state.entries.forEach(entry => {
    const tile = add('section', entry.text);
    if (state.phase === 'vote' && state.playing && !state.voted && !entry.own)
      button('Vote for this', () => request('vote', {entry:entry.id}), tile);
    if (state.phase === 'scores')
      add('p', entry.name + ' · +' + entry.points + (entry.points === Math.max(...state.entries.map(e => e.points)) ? ' · Round winner' : ''), tile);
  });
  if (['scores','finished'].includes(state.phase)) {
    const ranking = [...state.players].sort((a,b) => b.score - a.score);
    if (state.phase === 'finished')
      add('h2', 'Winner' + (ranking[0].score === ranking[1].score ? 's' : '') + ' · ' +
        ranking.filter(p => p.score === ranking[0].score).map(p => p.name).join(', '));
    add('h2', 'Scoreboard');
    ranking.forEach(p => add('p', p.name + ' · ' + p.score));
    if (state.solo && state.phase === 'finished')
      button('Play Solo Again', () => request('solo', {raunchy: raunchyPreference}));
    if (state.host && state.phase === 'scores')
      button(state.round === state.total_rounds ? 'Show final results' : 'Next round', () => request('next'));
  }
}
render();
refresh();
setInterval(() => {if (!busy) refresh();}, 850);
</script></html>"""


class Handler(BaseHTTPRequestHandler):
    def reply(self, payload, status=200, html=False):
        body = (payload if html else json.dumps(payload)).encode()
        self.send_response(status)
        self.send_header("Content-Type", ("text/html" if html else "application/json") + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/":
            return self.reply(PAGE, html=True)
        if url.path != "/api":
            return self.reply(dict(error="Page not found."), 404)
        params = parse_qs(url.query)
        with lock:
            room = rooms.get(params.get("code", [""])[0])
            token = params.get("token", [""])[0]
            result = view(room, token) if room and (token == room["host"] or token in room["players"]) else None
        self.reply(result if result else dict(error="Room session expired. Join again in a new tab."), 200 if result else 404)

    def do_POST(self):
        if self.path != "/api":
            return self.reply(dict(error="Page not found."), 404)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 4096:
                raise ValueError("Invalid request size.")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("Invalid request.")
            with lock:
                result = change(data)
        except (ValueError, TypeError) as error:
            return self.reply(dict(error=str(error)), 400)
        self.reply(result)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Plot Twist with narrator voices: open http://localhost:8000", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
