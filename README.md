# Breakfast and Breakups with Lady Desire

A 24/7 cooking and relationship show for [The Puppet Network](https://www.thepuppet.network). Real recipes and real advice, from a puppet who's been married four times.

Serve it hot. Let it go.

## Put it on the streaming PC

The TPN Control Center installs it by itself when the network's schedule says it's ready. To do it by hand, in PowerShell:

    irm https://raw.githubusercontent.com/tinymana/TPN-bnb/main/install.ps1 | iex

It shares the voices Your Weather Live already installed. Run it again any time to update. Your settings, key and recordings are kept.

| What | Address |
|---|---|
| Dashboard | http://127.0.0.1:8015/ |
| OBS browser source, 1920 x 1080, with "Control audio via OBS" on | http://127.0.0.1:8015/studio/?obs |

## Add a recipe

Make a file called `episodes/mine/recipes.txt` and write it the way `show/data/recipes.txt` does. She'll have it on the air within a quarter of an hour of the voices being recorded. The cards, the whisking and the pan all happen by themselves.

    = Title | recipe | Serves 2 | 20 minutes
    in: What she says first.
    got: How she reads out the ingredients.
    + 2 | eggs
    > Step title | What the card says | 5 min | Medium | Golden
    : What she says while she does it.
    out: What she says at the end.
    allergens: egg

## What she's got

- 33 original recipes, written in cups and grams, with allergens
- 18 cooking lessons and breakfast rescues, where the advice comes out of the pan
- 16 letters, 5 rounds of Red Flag, Green Flag, and more talks and stories about her four husbands
- That's about 80 minutes with nothing repeated. New episodes are written in the Claude app and arrive with updates. The Claude key is only for answering viewers, with Haiku, for at most 25 cents a day
- People can leave her a relationship question on the website. It waits for her next show, for up to a week, and she takes one every now and then (`question_every_minutes` in `settings.json`). She doesn't read the YouTube chat, unless you set `chat` to `true`

## The rules it never breaks

- Poultry, ground meat, eggs, leftovers and rice follow standard food safety temperatures and times. A new recipe that leaves one out doesn't air.
- Letters written for the show say so on screen.
- A message that sounds like somebody is in danger never goes on air. The dashboard shows it to you straight away.
- She's funny about the situation, never about the person.

## Where things are

| Folder | What's in it |
|---|---|
| `show/` | the engine. `program.py` decides what airs and checks new recipes, `data/recipes.txt` is the recipe box, `bible/` is who she is |
| `episodes/shelf/` | her letters, talks and lessons as plain text. Put your own in `episodes/mine/` |
| `studio/` | the picture: Lady Desire, her kitchen and the cards |
| `index.html`, `site/` | the website |
| `web/` | the website's question box: two small tables and one function on Supabase |
| `tools/` | turns the Blender files and sounds into what the page uses |

`START_DEMO.bat` on Windows or `./start_demo.sh` runs the whole channel with captions and no voices.

    npm install && npm run build      after changing anything in studio/src
    npm test                          no internet needed
    python tools/site.py              after changing recipes or letters, to update the website
