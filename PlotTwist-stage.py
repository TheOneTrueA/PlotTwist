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
PLAYER_PROMPTS = [
    "You have to share a tiny apartment with {player} for a month",
    "You and {player} are chosen to host a live game show",
    "You have to let {player} pick your outfit for the rest of the week",
    "You go on a road trip with {player} and a trunk full of mystery boxes",
    "You and {player} inherit a restaurant that only opens at midnight",
    "You're paired with {player} for a dance competition on live TV",
    "You and {player} get a million dollars to throw one party",
    "You have to escape a haunted hotel with {player}",
]
RAUNCHY_PROMPTS = [
    "You can flirt without ever embarrassing yourself",
    "Your ex pays you a dollar every time they think about you",
    "You can turn any awkward silence into sexual tension",
    "You have a perfect ass in every pair of jeans",
    "You can delete one drunk text from everyone's memory",
    "You get a standing ovation every time you leave a room",
    "You can make any outfit fit exactly how you want",
    "You get a free drink every time someone flirts with you",
    "You can make your crush text first",
    "You get a personal assistant who handles all your awkward conversations",
    "You can make any party end exactly when you want to go home",
    "You can pull off a dramatic entrance anywhere",
    "You get one night in a hotel suite you could never afford",
    "You always know when someone is lying about their height",
    "You get to pick the song that plays whenever you enter a room",
    "You can talk your way into any VIP section",
    "You get the last word in every breakup",
    "You can skip to the good part of any date",
    "You look hot in every security camera recording",
    "You can make any bartender remember your order",
    "You get paid every time somebody overshares with you",
    "You can turn a bad first date into a great story",
    "You get invited to every afterparty",
    "You can make your voice sound sexy on command",
    "You finally get back everything you left at your ex’s place",
    "You can find out exactly why someone unfollowed you",
    "You can erase one bad decision from history",
    "You get a free makeover from a celebrity stylist",
    "You can make your hangover disappear instantly",
    "You get to write your own Wikipedia page",
    "You can make any bed feel like a five-star hotel bed",
    "You get a million dollars for giving up your worst habit",
    "You never have to make small talk again",
    "You can get a refund for any date that wasted your time",
    "You get to be the hot one in every group photo",
    "You can summon a getaway car with a whistle",
    "You can make anyone forget the last thing you said",
    "You always know whether a compliment is sincere",
    "You can get a job offer just by walking into the building",
    "You can tell whether someone actually washed their hands",
    "You get a week of paid vacation whenever you get dumped",
    "You can make any restaurant serve breakfast at midnight",
    "You can make a room go silent by raising one eyebrow",
    "You win the lottery with numbers you picked while drunk",
    "You can make your trashiest outfit look like high fashion",
    "You get a secret door in your house that leads to your favorite bar",
    "You can convince any DJ to play your request",
    "You get front-row seats to any event",
    "You can make a parking ticket disappear by crying",
    "You get free therapy from someone who already knows the whole story",
    "You can borrow any celebrity’s confidence for an hour",
    "You get to approve the story everyone tells about how you met",
    "You can turn any group chat argument into a cash settlement",
    "You get a paid sponsorship for whatever you’re doing right now",
    "You can exchange one shitty memory for a really good nap",
    "You can make anyone give you a straight answer",
    "You get a free tattoo from the best artist in town",
    "You can have any package delivered in sixty seconds",
    "You get to give your younger self one piece of advice",
    "You can make anyone say the quiet part out loud",
    "You get a trophy for something nobody else knows you did",
    "You can get a table for six without a reservation",
    "You always pick the fastest line at the airport",
    "You get to cancel any plan by clapping twice",
    "You can make any landlord lower the rent",
    "You can tell if somebody is about to kiss you",
    "You get a professional hype person for your next big decision",
    "You can get your money back on every questionable online purchase",
    "You get to shut down gossip about yourself with one sentence",
    "You never have to see your neighbor while taking out the trash",
    "You get paid royalties every time someone says your name",
    "You can get any snoring person to roll over from across the room",
    "You can get the truth about what happened at the bachelor party",
    "You can turn any closet into a walk-in closet",
    "You can leave any restaurant without waiting for the check",
    "You get to name the person of the year",
    "You can instantly recognize someone you matched with three years ago",
    "You get backstage access to your favorite show",
    "You can make any karaoke song sound incredible",
    "You get to read all the notes people wrote about you in high school",
    "You can get anyone’s password hint by looking them in the eye",
    "You get a free moving crew every time you leave a bad relationship",
    "You can call in one favor from everyone you’ve ever flirted with",
    "You can tell how a date will go from their first text",
    "You get a flawless fake tan every time",
    "You can make any outfit look like it cost a thousand dollars",
    "You get to choose the host of your own roast",
    "You can hear what people say the second you leave the room",
    "You get to attend your own funeral in disguise",
    "You can get any phone call over with in thirty seconds",
    "You can fire someone from the group chat",
    "You get an apology from the person who owes you one",
    "You can get a free upgrade by saying “we’re celebrating.”",
    "You get to pick who sits next to you on every flight",
    "You can delete any photo by pointing at it",
    "You always find a bathroom before it becomes an emergency",
    "You can trade your worst first impression for a do-over",
    "You get to pick a stranger to negotiate your next raise",
    "You can make somebody’s autocorrect snitch on them",
    "You never accidentally unmute yourself again",
    "You get paid to stay home in your underwear",
    "You can make one rumor about yourself come true",
    "You get to see the deleted scenes from your own life",
    "You can turn your most embarrassing moment into a tax deduction",
    "You get everything you put on your vision board",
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
    "the safeword is “per my last email.”",
    "your ex gets a producer credit",
    "the whole thing gets reviewed on Yelp",
    "a man in cargo shorts explains the rules to you twice",
    "the audience can vote to make it worse",
    "you have to Venmo somebody’s dad first",
    "you have to say “mommy” into a microphone to activate it",
    "everyone gets a receipt with your full legal name on it",
    "there’s a two-drink minimum and both drinks are warm milk",
    "someone asks if you’re old enough to be doing that, then offers you a senior discount",
    "the only available outfit is a wet pair of jeans",
    "it gets introduced at brunch as “your little thing.”",
    "there’s a live reaction cam pointed at your ass",
    "the dress code is “court-appropriate slutty.”",
    "the person running it keeps saying “that’s how we did it in the Navy.”",
    "someone from HR asks if you have an extra pair of underwear",
    "your mom gets a push notification titled “She did it again.”",
    "the price goes up every time you say “daddy.”",
    "they make you take your shoes and one eyebrow off",
    "somebody keeps pronouncing your name like a medication",
    "you have to explain why you brought lube to a dry event",
    "you’re sponsored by generic yeast infection cream",
    "an old man says “that used to be my thing” and refuses to elaborate",
    "the stripper you hired turns out to be a very thorough tax professional",
    "the only person allowed to clap is the guy you ghosted",
    "somebody’s phone connects to Bluetooth at the worst possible second",
    "you get booed for making eye contact",
    "a voice from the ceiling says “we talked about this.”",
    "the backup plan is legally considered a second marriage",
    "the “skip intro” button makes it start over",
    "they insist the sex swing is “an accessibility feature.”",
    "you have to announce it in your customer service voice",
    "your priest says “again?” before you finish explaining",
    "your landlord describes it as “normal wear and tear.”",
    "the group chat demands an unedited timestamped video",
    "somebody’s plus-one turns out to be their divorce lawyer",
    "there’s a mandatory urine sample and no bathroom",
    "it comes with a sash that says “IT’S COMPLICATED.”",
    "someone asks if it’s your first time, and the room laughs before you answer",
    "there’s a complimentary photographer who specializes in mugshots",
    "the entire staff calls you by your old screen name",
    "somebody bangs on the wall and yells “use your words.”",
    "the consent form includes a little drawing of a horse nobody can explain",
    "the only thing in the goodie bag is a single loose birth control pill",
    "the guy who definitely wasn’t invited brought a ring light",
    "a bouncer calls it “repeat offender behavior.”",
    "you have to provide three professional references and one booty call",
    "a coupon printer keeps spitting out paternity tests",
    "your phone autocorrects “thank you” to “please finish.”",
    "it comes with a wristband that says “I MAKE IT WEIRD.”",
    "somebody says “we can fix that in post” while looking directly at you",
    "the final price includes a $40 audacity fee",
    "someone submits it to a church raffle",
    "there’s a man in the corner holding your bra like a lost-and-found item",
    "nobody can proceed until someone admits who farted",
    "you can only do it in a Bass Pro Shops parking lot",
    "it pauses every six minutes for a mattress ad",
    "a bartender quietly slides you a glass of water and a business card for mediation",
    "someone from your hometown calls it “a cry for help” on Facebook",
    "you have to hold it together while somebody peels off a wet Band-Aid",
    "your dad puts it on the fridge",
    "your reward arrives in a bag marked “EVIDENCE.”",
    "someone keeps moaning with the confidence of a person who’s never been shushed",
    "you have to share the credit with a man who says “hubby” about himself",
    "the guest of honor is whoever leaked the screenshots",
    "the whole time, a baby monitor is picking up two adults discussing alimony",
    "someone says “let’s unpack that” and produces a folding table",
    "the applause sign lights up while you’re still pulling your pants up",
    "there are two identical doors marked “AFTERCARE” and “ACCOUNTING.”",
    "your emergency contact hangs up as soon as they hear your voice",
    "you have to explain the stain to a woman named Barb",
    "somebody already told the waiter it was your first time",
    "the terms and conditions refer to you as “the squeaky party.”",
    "the grand prize is a gift card with $1.73 on it",
    "a man in a robe asks if you’re emotionally ready for the deluxe package",
    "your grandma says she’s seen better and has the Polaroids to prove it",
    "the judge awards custody of your dignity to the other party",
    "an intern asks if everyone can do it again for the vertical video",
    "the guy with the clipboard calls your underwear “a scheduling conflict.”",
    "a small dog humps your leg with the focus of an Olympic athlete",
    "you have to pose for a photo with the item they removed",
    "it gets described in the minutes as “the incident with the towel.”",
    "a lady in a headset whispers “save it for the reunion.”",
    "somebody brings a charcuterie board to what is clearly a confrontation",
    "you have to apologize to a folding chair before you can leave",
    "everything smells faintly of ass and buttered popcorn",
    "you find out “open bar” was somebody’s nickname",
    "your ex’s new partner asks if you can show them how you did it",
    "the smoke machine only works when you say something regrettable",
    "the person in charge says “no teeth” with zero context",
    "an entire bowling league has money riding on how long you last",
    "they keep the panties and validate your parking",
    "your performance review is just a long sigh and the word “enthusiastic.”",
    "it’s hosted by two people who are actively breaking up",
    "someone blows an air horn every time you say “I can explain.”",
    "the bartender keeps a running tab labeled “Daddy Issues.”",
    "your reward comes wrapped in the underwear you lost in 2019",
    "somebody yells “use the other hole” and everyone turns toward you",
    "you have to go back inside and ask for your dignity at the front desk",
    "your choices are “take a bow” and “explain the rash.”",
]
CONNECTORS = [
    ", but ", " only when ", " as long as ",
    " unless ", " even though ", " because ", " until ",
    " every time ", ", which is awkward because ",
    ", and the catch is that ",
]
ROUNDS_PER_GAME = 5
DISCARDS_PER_ROUND = 3
WRITE_IN_CHANCE = 0.50
WRITE_IN_LIMIT = 160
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
        write_in_only=room["write_in_only"],
        discards_left=DISCARDS_PER_ROUND - room["discards"].get(token, 0),
        write_in_limit=WRITE_IN_LIMIT,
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


def draw_card(room, hand, *, allow_write_in=True):
    if allow_write_in and random.random() < WRITE_IN_CHANCE:
        return None
    return random.choice([twist for twist in room["twists"] if twist not in hand])


def deal_hand(room, *, allow_write_in=True):
    if room["write_in_only"] and allow_write_in:
        return [None]
    hand = []
    for _ in range(6):
        hand.append(draw_card(room, hand, allow_write_in=allow_write_in))
    return hand


def submit_play(room, token, card, connector, written=""):
    players = room["players"]
    hand = players[token]["hand"]
    twist = hand[card]
    if twist is None:
        if not isinstance(written, str):
            raise ValueError("Enter a write-in.")
        twist = " ".join(written.split())
        if not 1 <= len(twist) <= WRITE_IN_LIMIT:
            raise ValueError(f"Enter a write-in of 1 to {WRITE_IN_LIMIT} characters.")
    if not room["write_in_only"] or token in room["bots"]:
        replacement = draw_card(room, hand, allow_write_in=token not in room["bots"])
        hand.pop(card)
        hand.append(replacement)
    line = room["prompts"][room["round"] - 1] + CONNECTORS[connector] + twist
    room["plays"][token] = line if line.endswith((".", "!", "?")) else line + "."
    if len(room["plays"]) == len(players):
        room["entries"] = list(room["plays"].items())
        random.shuffle(room["entries"])
        room["phase"] = "reveal"


def start_round(room):
    room.update(phase="pick", round=room["round"] + 1, plays={}, votes={}, entries=[], shown=0, discards={})
    index = room["round"] - 1
    if index == room["player_prompt_index"]:
        # Solo bots can be named too. Skip the local seat called "You".
        seats = room["bots"] or list(room["players"])
        name = room["players"][random.choice(seats)]["name"]
        room["prompts"][index] = random.choice(PLAYER_PROMPTS).format(player=name)
    for bot in room["bots"]:
        hand = room["players"][bot]["hand"]
        submit_play(room, bot, random.randrange(len(hand)), random.randrange(len(CONNECTORS)))


def set_deck(room, raunchy, write_in_only):
    room["write_in_only"] = write_in_only
    room["raunchy"] = raunchy
    room["twists"] = TWISTS + RAUNCHY_TWISTS if raunchy else TWISTS
    prompts = PROMPTS + RAUNCHY_PROMPTS if raunchy else PROMPTS
    room["prompts"] = random.sample(prompts, ROUNDS_PER_GAME)
    room["player_prompt_index"] = random.randrange(ROUNDS_PER_GAME)
    for player in room["players"].values():
        player["hand"] = deal_hand(room)


def change(data):
    action = data.get("action")
    if action in ("host", "solo"):
        code = secrets.token_hex(3).upper()
        while code in rooms:
            code = secrets.token_hex(3).upper()
        token = secrets.token_urlsafe(24)
        room = rooms[code] = dict(host=token, players={}, phase="lobby", round=0,
                           entries=[], plays={}, votes={}, shown=0, bots=[], discards={})
        set_deck(room, data.get("raunchy", True) is True, data.get("write_in_only") is True)
        if action == "solo":
            room["bots"] = [secrets.token_urlsafe(24) for _ in range(2)]
            for seat, name in zip([token, *room["bots"]], ["You", "Twist Bot 1", "Twist Bot 2"]):
                room["players"][seat] = dict(name=name, score=0, hand=deal_hand(room, allow_write_in=seat == token))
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
        players[token] = dict(name=name, score=0, hand=deal_hand(room))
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
        raunchy = data.get("raunchy", room["raunchy"]) is True
        write_in_only = data.get("write_in_only", room["write_in_only"]) is True
        if (raunchy, write_in_only) != (room["raunchy"], room["write_in_only"]):
            set_deck(room, raunchy, write_in_only)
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
    elif action == "discard" and not room["write_in_only"] and phase == "pick" and token in players and token not in room["plays"]:
        hand = players[token]["hand"]
        card = data.get("card")
        used = room["discards"].get(token, 0)
        if data.get("round") != room["round"] or data.get("discards_left") != DISCARDS_PER_ROUND - used:
            return view(room, token)
        if used >= DISCARDS_PER_ROUND:
            raise ValueError("You’ve used all three discards this round.")
        if type(card) is not int or not 0 <= card < len(hand):
            raise ValueError("Choose a chaos card to discard.")
        hand[card] = draw_card(room, hand)
        room["discards"][token] = used + 1
    elif action == "play" and phase == "pick" and token in players and token not in room["plays"]:
        hand = players[token]["hand"]
        card, connector = data.get("card"), data.get("connector")
        if type(card) is not int or not 0 <= card < len(hand) or type(connector) is not int or not 0 <= connector < len(CONNECTORS):
            raise ValueError("Choose a connector and a chaos card.")
        submit_play(room, token, card, connector, data.get("written", ""))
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

.result-splash {
  text-align: center;
  padding: clamp(18px, 5vw, 48px);
  border: 2px solid var(--gold);
  border-radius: 24px;
  background: radial-gradient(ellipse at top, #48285f, #21152f 70%);
  color: #fff7e6;
}
.result-splash h2 { margin: 0.3em 0 0.65em; overflow-wrap: anywhere; }
.result-label {
  color: var(--gold);
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.11em;
}
.winning-card {
  margin: 16px auto;
  max-width: 42rem;
  padding: clamp(14px, 4vw, 28px);
  border: 4px solid var(--gold);
  border-radius: 18px;
  background: var(--paper);
  color: var(--ink);
  box-shadow: 0 10px 0 #100917, 0 18px 34px #0c0615;
  animation: winner-pop 560ms cubic-bezier(.19,.9,.32,1.22) both;
}
.winning-card .result-label { color: var(--ink); margin-top: 0; }
.winning-card blockquote { margin: 0; font-size: clamp(1.25rem, 4vw, 2rem); font-weight: 800; }
.result-splash details { margin-top: 24px; }
.result-splash summary { cursor: pointer; }
.result-splash { position: relative; isolation: isolate; }
.confetti { position: absolute; inset: 0; overflow: hidden; border-radius: inherit; pointer-events: none; z-index: -1; }
.confetti span {
  position: absolute;
  top: 0;
  left: var(--x);
  width: 8px;
  height: 12px;
  border-radius: 2px;
  background: var(--color);
  animation: confetti-fall var(--time) var(--delay) ease-out both;
}
@keyframes confetti-fall {
  from { opacity: 0; transform: translate(0, -16px) rotate(0); }
  12% { opacity: 1; }
  to { opacity: 0; transform: translate(var(--drift), var(--fall)) rotate(var(--spin)); }
}
.write-in { display: block; margin: 10px 0; }
.write-in input { width: 100%; }
.final-splash {
  background: radial-gradient(ellipse at top, #5b326b, #21152f 72%);
  animation: winner-pop 500ms ease-out both;
}
.champion-name {
  display: block;
  color: var(--gold);
  font-size: clamp(2.25rem, 9vw, 5rem);
  font-weight: 950;
  line-height: 1.05;
  overflow-wrap: anywhere;
}
.champion-score { font-size: 1.5rem; font-weight: 800; text-shadow: 0 2px #21152f; }
.standings { list-style: none; padding: 0; max-width: 34rem; margin-inline: auto; text-align: left; }
.standings li {
  display: grid;
  grid-template-columns: 3.2rem minmax(0, 1fr) auto;
  gap: 0.5rem;
  align-items: center;
  margin-top: 8px;
  padding: 12px;
  border-radius: 12px;
  background: #30203d;
  overflow-wrap: anywhere;
}
.standing-place { color: var(--gold); font-weight: 800; }
@keyframes winner-pop {
  from { opacity: 0; transform: translateY(24px) scale(.87); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}
@media (prefers-reduced-motion: reduce) {
  .winning-card, .final-splash { animation: none; }
  .confetti { display: none; }
}
.volume-setting {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 0 8px;
  align-items: center;
  margin: 12px 0;
}
.volume-setting input { grid-row: 2; width: 100%; margin: 0; accent-color: var(--mint); }
.volume-setting span:last-child { grid-row: 2; min-width: 3ch; text-align: right; }
</style>
<main><h1>Plot Twist</h1><div id="game"></div><p id="error" role="alert"></p></main>
<script>
const game = document.querySelector('#game');
const error = document.querySelector('#error');
let session = JSON.parse(sessionStorage.getItem('plot-twist') || 'null');
let state, snapshot, card, connector, busy = false, refreshing = false, actionGeneration = 0;
let written = '';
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
      syncAudioLevels();
      render();
    } else if (result.token) {
      settingsOpen = false;
      state = snapshot = card = connector = undefined;
      written = '';
      stackedRound = stackedCount = 0;
      session = result;
      sessionStorage.setItem('plot-twist', JSON.stringify(session));
      render();
    } else update(result);
    error.textContent = '';
  } catch (failure) { error.textContent = failure.message; }
  finally { busy = false; refresh(); }
}
let audio, effectsBus, musicBus, musicTimer, musicStep = 0, soundEnabled = false;
const volumeSettings = [
  ['music', 'Background music', 18],
  ['effects', 'Sound effects & victory fanfare', 65],
  ['narrator', 'Narrator volume', 85],
];
const volumes = Object.fromEntries(volumeSettings.map(([key, , fallback]) => {
  const saved = localStorage.getItem('plot-twist-volume-' + key);
  const value = saved === null ? fallback : Number(saved);
  return [key, Number.isFinite(value) ? Math.max(0, Math.min(100, value)) : fallback];
}));
const musicChords = [
  [48, 55, 59, 64], [45, 52, 55, 60], [41, 48, 52, 57], [43, 50, 55, 59],
];
function syncAudioLevels() {
  if (!audio) return;
  const quiet = ['reveal', 'scores', 'finished'].includes(state?.phase);
  effectsBus.gain.setTargetAtTime(soundEnabled ? volumes.effects / 100 : 0, audio.currentTime, 0.02);
  musicBus.gain.setTargetAtTime(soundEnabled && !quiet ? volumes.music / 100 : 0, audio.currentTime, 0.08);
}
function playTone(bus, frequency, start, duration, peak, waveform) {
  const tone = audio.createOscillator();
  const envelope = audio.createGain();
  tone.type = waveform;
  tone.frequency.value = frequency;
  envelope.gain.setValueAtTime(0, start);
  envelope.gain.linearRampToValueAtTime(peak, start + 0.018);
  envelope.gain.exponentialRampToValueAtTime(0.0001, start + duration);
  tone.connect(envelope).connect(bus);
  tone.start(start);
  tone.stop(start + duration);
}
function playMusicPhrase() {
  if (!soundEnabled || audio.state !== 'running' || !volumes.music ||
      ['reveal', 'scores', 'finished'].includes(state?.phase)) return;
  const chord = musicChords[musicStep++ % musicChords.length];
  chord.forEach((note, index) => {
    const frequency = 440 * 2 ** ((note - 69) / 12);
    playTone(musicBus, frequency, audio.currentTime + index * 0.52, 1.2, 0.075, 'sine');
  });
}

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
  if (cue === 'finished') {
    [523.25, 659.25, 783.99, 1046.5].forEach((pitch, index) => {
      playTone(effectsBus, pitch, now + index * 0.13, 0.45, 0.14, 'triangle');
    });
    [523.25, 659.25, 783.99, 1046.5].forEach(pitch => {
      playTone(effectsBus, pitch, now + 0.68, 1.05, 0.055, 'triangle');
    });
    return;
  }
  cues[cue].forEach((pitch, index) => {
    playTone(effectsBus, pitch, now + index * 0.095, 0.18, 0.09, 'triangle');
  });
}
async function toggleSound() {
  if (soundEnabled) {
    soundEnabled = false;
    clearInterval(musicTimer);
    window.speechSynthesis?.cancel();
    syncAudioLevels();
  } else {
    try {
      if (!audio) {
        audio = new AudioContext();
        effectsBus = audio.createGain();
        musicBus = audio.createGain();
        effectsBus.connect(audio.destination);
        musicBus.connect(audio.destination);
      }
      await audio.resume();
      if (audio.state !== 'running' || soundEnabled) return;
      soundEnabled = true;
      syncAudioLevels();
      playCue(state?.phase === 'finished' ? 'finished' : 'pick');
      playMusicPhrase();
      musicTimer = setInterval(playMusicPhrase, 2600);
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
  line.volume = volumes.narrator / 100;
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
  }, label).disabled = !soundEnabled;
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
  filter.connect(effectsBus);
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
  if (state?.round !== result.round) {
    card = connector = undefined;
    written = '';
  } else if (result.discards_left < state.discards_left) {
    written = '';
  }
  if (result.phase === 'finished' && state?.phase !== 'finished') {
    playCue('finished');
  } else if (result.host && state) {
    if (result.phase === 'reveal' && result.entries.length > (state.phase === 'reveal' ? state.entries.length : 0)) {
      playCue('reveal');
    } else if (state.phase !== result.phase || state.round !== result.round) {
      if (result.phase !== 'reveal') playCue(result.phase);
    }
  }
  const previous = state;
  snapshot = next;
  state = result;
  syncAudioLevels();
  const focused = document.activeElement;
  const selection = focused?.id === 'write-in'
    ? [focused.selectionStart, focused.selectionEnd] : null;
  render();
  if (selection) {
    const input = document.getElementById('write-in');
    input?.focus({preventScroll: true});
    input?.setSelectionRange(...selection);
  }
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
const preferenceKeys = {raunchy: 'plot-twist-raunchy', write_in_only: 'plot-twist-write-in-only'};
const gamePreferences = {
  raunchy: localStorage.getItem(preferenceKeys.raunchy) !== 'false',
  write_in_only: localStorage.getItem(preferenceKeys.write_in_only) === 'true',
};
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
  for (const [key, text] of volumeSettings) {
    const label = add('label', '', panel);
    label.className = 'volume-setting';
    add('span', text, label);
    const slider = add('input', '', label);
    slider.type = 'range';
    slider.min = 0;
    slider.max = 100;
    slider.value = volumes[key];
    const value = add('span', volumes[key] + '%', label);
    value.setAttribute('aria-hidden', 'true');
    slider.oninput = () => {
      volumes[key] = Number(slider.value);
      value.textContent = slider.value + '%';
      localStorage.setItem('plot-twist-volume-' + key, slider.value);
      syncAudioLevels();
    };
  }
  if (state && (!state.host || state.phase !== 'lobby')) return;
  for (const [key, text] of [
    ['raunchy', 'Raunchy prompts & chaos cards'],
    ['write_in_only', 'Write-in Only'],
  ]) {
    const row = add('div', '', panel);
    const label = add('label', text + ' ', row);
    const option = add('input', '', label);
    option.type = 'checkbox';
    option.style.display = 'inline-block';
    option.checked = state?.[key] ?? gamePreferences[key];
    option.onchange = () => {
      gamePreferences[key] = option.checked;
      localStorage.setItem(preferenceKeys[key], String(option.checked));
      if (state) request('deck', {[key]: option.checked}).then(render);
    };
  }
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
    button('Play Solo', () => request('solo', gamePreferences), actions);
    button('Host Game', () => request('host', gamePreferences), actions);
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
  showSettings();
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
  if (['pick', 'vote'].includes(state.phase)) add('h2', state.prompt);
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
    const selectedCard = state.write_in_only ? 0 : card;
    if (!state.write_in_only)
      choices('Chaos card', state.hand.map(item => item ?? 'Write-in'), card, index => card = index);
    const isWriteIn = state.hand[selectedCard] === null;
    let input;
    if (isWriteIn) {
      const label = add('label', 'Write your own chaos card', game);
      label.className = 'write-in';
      input = add('input', '', label);
      input.id = 'write-in';
      input.maxLength = state.write_in_limit;
      input.value = written;
    }
    const preview = add('p', '');
    const lockIn = button('Lock in', () => request('play', {card:selectedCard, connector, written}));
    if (!state.write_in_only) {
      const discard = button('Discard selected card (' + state.discards_left + ' left)', () => {
        request('discard', {card, round:state.round, discards_left:state.discards_left});
      });
      discard.disabled = card === undefined || state.discards_left === 0;
    }
    function updatePreview() {
      const twist = isWriteIn ? written.trim().replace(/\\s+/g, ' ') : state.hand[card];
      const line = connector !== undefined && twist ? state.prompt + state.connectors[connector] + twist : '';
      preview.hidden = !line;
      preview.textContent = line && !/[.!?]$/.test(line) ? line + '.' : line;
      lockIn.disabled = !line;
    }
    if (input) input.oninput = () => {
      written = input.value;
      updatePreview();
    };
    updatePreview();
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
  if (state.phase === 'vote') {
    state.entries.forEach(entry => {
      const tile = add('section', entry.text);
      if (state.playing && !state.voted && !entry.own)
        button('Vote for this', () => request('vote', {entry:entry.id}), tile);
    });
    return;
  }
  if (state.phase === 'scores') {
    renderRoundResults();
    return;
  }
  if (state.phase === 'finished') renderFinalResults();
}

function resultSplash(label, heading) {
  const splash = add('section', '');
  splash.className = 'result-splash';
  splash.setAttribute('aria-labelledby', 'result-heading');
  splash.setAttribute('aria-live', 'polite');
  add('p', label, splash).className = 'result-label';
  add('h2', heading, splash).id = 'result-heading';
  if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const confetti = add('div', '', splash);
    confetti.className = 'confetti';
    confetti.setAttribute('aria-hidden', 'true');
    const colors = ['#ffd76d', '#e8a6ff', '#ff88ab', '#89e5cf', '#8fcaff'];
    const count = state.phase === 'finished' ? 60 : 30;
    for (let i = 0; i < count; i++) {
      const piece = add('span', '', confetti);
      piece.style.setProperty('--x', Math.random() * 100 + '%');
      piece.style.setProperty('--color', colors[i % colors.length]);
      piece.style.setProperty('--time', 1700 + Math.random() * 1200 + 'ms');
      piece.style.setProperty('--delay', Math.random() * 420 + 'ms');
      piece.style.setProperty('--drift', Math.random() * 140 - 70 + 'px');
      piece.style.setProperty('--fall', 210 + Math.random() * 280 + 'px');
      piece.style.setProperty('--spin', Math.random() * 1080 - 540 + 'deg');
    }
    setTimeout(() => confetti.remove(), 3400);
  }
  return splash;
}

function renderRoundResults() {
  const topVotes = Math.max(...state.entries.map(entry => entry.points));
  const winners = state.entries.filter(entry => entry.points === topVotes);
  const splash = resultSplash('Round ' + state.round + ' of ' + state.total_rounds,
    winners.length === 1 ? winners[0].name + ' wins the round!' : 'It’s a tie!');
  winners.forEach(entry => {
    const tile = add('article', '', splash);
    tile.className = 'winning-card';
    add('p', entry.name + ' · ' + voteLabel(entry.points), tile).className = 'result-label';
    add('blockquote', entry.text, tile);
  });
  const tally = add('details', '', splash);
  add('summary', 'See all cards and votes', tally);
  [...state.entries].sort((a, b) => b.points - a.points).forEach(entry => {
    add('p', entry.name + ' · ' + voteLabel(entry.points) + ' — ' + entry.text, tally);
  });
  if (state.host)
    button(state.round === state.total_rounds ? 'Show final results' : 'Next round', () => request('next'));
}

function voteLabel(count) {
  return count + (count === 1 ? ' vote' : ' votes');
}

function renderFinalResults() {
  const ranking = [...state.players].sort((a, b) => b.score - a.score);
  const topScore = ranking[0].score;
  const winners = ranking.filter(player => player.score === topScore);
  const splash = resultSplash('Final results', winners.length === 1 ? 'Plot Twist Champion' : 'Plot Twist Co-Champions');
  splash.classList.add('final-splash');
  winners.forEach(player => add('strong', player.name, splash).className = 'champion-name');
  add('p', topScore + (topScore === 1 ? ' point' : ' points'), splash).className = 'champion-score';

  const standings = add('ol', '', splash);
  standings.className = 'standings';
  let place = 1;
  ranking.forEach((player, index) => {
    if (index && player.score < ranking[index - 1].score) place = index + 1;
    if (place === 1) return;
    const row = add('li', '', standings);
    row.value = place;
    const ordinal = new Intl.PluralRules('en', {type: 'ordinal'}).select(place);
    const suffix = {one: 'st', two: 'nd', few: 'rd', other: 'th'}[ordinal];
    add('span', place + suffix, row).className = 'standing-place';
    add('strong', player.name, row);
    add('span', player.score + (player.score === 1 ? ' point' : ' points'), row);
  });
  if (state.solo) button('Play Solo Again', () => request('solo', gamePreferences));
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
