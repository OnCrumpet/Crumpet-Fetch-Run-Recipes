# Crumpet Fetch run recipes

[Crumpet Market](https://github.com/OnCrumpet/Crumpet-Market) is an app store that only shows what
runs on the device. On Linux it also sets Windows programs up to run through Proton.
Many run as they are. Some need more: a newer build of Proton, a library of
Microsoft's put in first, one of their own switched off, a setting written before
the program first starts. People work that out one program at a time, and a **run
recipe** is that knowledge written down once, so that everybody's install does it.

This repository is where run recipes are shared. Each is one small file in
[`recipes/`](recipes). Every copy of Crumpet Market fetches the list published from here, so a recipe
added or mended here reaches people without a new version of Crumpet Market.

Recipes that say where to *download* an app from are a different thing and live in
[Crumpet-Fetch-Recipes](https://github.com/OnCrumpet/Crumpet-Fetch-Recipes).

## What a run recipe is

```json
{
  "format": 1,
  "id": "ubisoft-connect",
  "name": "Ubisoft Connect",
  "installers": ["UbisoftConnectInstaller.exe"],
  "addresses": ["https://ubistatic3-a.akamaihd.net/orbit/launcher_installer/"],
  "winetricks": ["d3dcompiler_43", "corefonts"],
  "installer_arguments": ["/S"],
  "program": "drive_c/Program Files (x86)/Ubisoft/Ubisoft Game Launcher/UbisoftConnect.exe",
  "files": [
    { "path": "drive_c/users/{user}/AppData/Local/Ubisoft Game Launcher/settings.yaml",
      "content": "overlay:\n  enabled: false\n" }
  ],
  "notes": "Its overlay is switched off: it does not draw under Proton."
}
```

It says which installer it is for, and what that program needs. A run recipe says
**what, never how**: it cannot name a command to run. Everything it may set is
checked against what that kind of thing may hold.

| Field | |
|---|---|
| `format` | `1`. A copy of Crumpet Market that meets a recipe in a newer form leaves it out |
| `id` | Lower-case letters, digits and hyphens. The file is `<id>.json` |
| `name` | The program, as people call it |
| `installers` | The installer's file name, whatever the capitals. A `*` stands for part of one: `Battle.net-Setup*.exe` |
| `addresses` | Or where the installer is fetched from: the start of its `https` address. One of the two is needed |
| `proton` | `standard` or `ge`. Left out, the person's own choice stands, and theirs always wins over a recipe's |
| `umu` | `{ "id": "umu-1174180", "store": "gog" }`: which game this is in the database `umu-run`, Lutris and Heroic share. Proton then applies the community's fixes for it by itself |
| `winetricks` | Pieces put into its Windows before the installer runs, by the names `winetricks` knows them by |
| `overrides` | Libraries to take from Windows' side or Wine's, or switch off: `"nvapi,nvapi64": "disabled"` (`native`, `builtin`, `native,builtin`, `builtin,native`, `disabled`) |
| `environment` | Settings of Proton, Wine and the graphics layers, by name. Only names beginning `PROTON_`, `DXVK_`, `VKD3D_`, `WINE_`, `STAGING_`, `SDL_`, `MESA_`, `RADV_` or `__GL_` |
| `installer_arguments` | What the installer is told, in place of what its kind is usually told (`/S`) |
| `program` | Where the program is once installed, inside its Windows: `drive_c/…/Thing.exe` |
| `arguments` | What the program is told each time it starts |
| `files` | Small settings files (16 KB at most) written inside its Windows before it is installed. `{user}` stands for the Windows user's name |
| `notes` | Anything the person should know, in a sentence or two |
| `tried` | `{ "date": "2026-11-30", "proton": "GE-Proton10-25", "system": "Arch Linux" }`: who ran it for real. Left out for a recipe nobody has run |

A word the format does not know makes the file no recipe at all, so that nothing is
ever quietly skipped.

## Adding or mending a run recipe

1. Write `recipes/<id>.json`. Where Lutris already has an install script for the
   program, Crumpet Fetch's command-line program drafts a recipe from it:

   ```sh
   crumpet-fetch run-recipe from-lutris ubisoft-connect > recipes/ubisoft-connect.json
   ```

   It takes over what a run recipe can say and lists, apart, what it cannot (a
   Lutris script may run any command; a run recipe may not). The draft is for you to
   read, not to trust.
2. Check its form, and see what an install would do with it:

   ```sh
   crumpet-fetch run-recipe check recipes/<id>.json
   ```

3. **Run it for real.** Copy it into `~/.config/crumpet/run-recipes/`, install the
   program with Crumpet Market, start it, and use it for a few minutes. Then say so under
   `tried`. A recipe nobody has run is accepted only marked as such, by leaving
   `tried` out.
4. Open a pull request, saying what the program did without the recipe and what it
   does with it.

## What is accepted

- **It is needed.** A program that installs and runs as it comes needs no recipe.
- **It does the least that works.** Each piece, override and setting is there
  because the program does not work without it, and the pull request says which
  problem each one answers.
- **It leads to the maker's own installer.** The `addresses` are where the maker
  itself serves the installer. Not a mirror, and nothing cracked, repacked or
  modified.
- **It only makes the program run.** Nothing that gets around a licence check, a
  sign-in or an anti-cheat.
- **`tried` is true.** The date, the Proton and the system are the ones it was
  really run with.

## Which recipe is used, and how people weigh in

Several recipes can fit one installer. On the program's page in Crumpet Market, "Set up
with" lists them all, and "No recipe" last. Which is used:

1. what the person chose there;
2. else a recipe of their own;
3. else the one that enough people **on the same kind of system** (`arch`,
   `debian`, `fedora`, `suse`, `alpine`, `crumpetos`, `other`) say works: at least three, and at
   least three for every one who says it does not;
4. else none. A recipe without that weight is offered, never used unasked.

The weight comes from people. Crumpet Market asks whoever installed a program with a shared
recipe whether it worked, and files the answer for them, under their GitHub name, as
a comment on the recipe's issue here (label `does-it-work`, opened by the workflow):

```text
works: yes
system: arch
proton: standard
```

`scripts/records.py` counts them every hour: one person's latest word per recipe,
and only comments in exactly that form. The counts are published beside the recipes
as `records` in `index.json`. To say more than yes or no, write an ordinary comment
on the issue: people read it, the script does not count it.

Votes are only as honest as the accounts behind them. A recipe whose record looks
made up is taken out by a maintainer, like any other bad recipe.

## Launchers' games

[`launchers/`](launchers) has the games that are played through their maker's own
launcher: Battle.net, Ubisoft Connect, the EA app and Rockstar's, a file for each. These
makers publish no list for others to read, so it is kept by hand. It is for
Crumpet Market to show the games beside every other store's, and to open the launcher on
the one chosen: that comes with a version after 0.11.0.

| Field of a game | |
|---|---|
| `id` | Small letters, digits and hyphens |
| `name` | As its maker writes it |
| `kind` | `action`, `adventure`, `arcade`, `puzzle`, `board`, `rpg`, `shooter`, `strategy`, `simulation`, `racing`, `sports` or `kids` |
| `code` | What the launcher knows it by (`WTCG` at Battle.net, `5266` at Ubisoft). Left out where that is not known: the launcher is then only opened |
| `steam` | Its number at Steam, if it is sold there too: its pictures come from there |
| `mac` | `true` where there is a version for the Mac |
| `free` | `true` where it costs nothing to play |

Check a change with `python3 scripts/launchers.py launchers`. A new launcher has to be
known to Crumpet Fetch first: how one is opened is never in a list.

Battle.net's codes are those in [Lutris](https://github.com/lutris/lutris)'s source, and
Ubisoft's numbers those people gathered in
[UPLAY_GAME_ID](https://github.com/Haoose/UPLAY_GAME_ID), read on 2026-12-24. [None has been
tried with a real launcher yet: say so in the pull request when you have.]

## Where the knowledge comes from

- Your own trying, first of all.
- [umu-database](https://github.com/Open-Wine-Components/umu-database), which maps a
  game at a store to the id that [umu-protonfixes](https://github.com/Open-Wine-Components/umu-protonfixes)
  knows it by. Naming that id under `umu` is often all a game needs.
- [Lutris](https://lutris.net)'s install scripts, as a starting point to convert and
  test. They are other people's work: say so in the pull request.

## How the list is published

On every change to `main`, the run recipes are put together as one file,
`index.json`, on the `published` branch. That file is what Crumpet Market fetches. Each
release of Crumpet Market also carries the list as it stood that day.

## Licence

The run recipes are facts about what a program needs in order to run, and are given
to the public domain under [CC0 1.0](LICENSE). The programs they set up belong to
their makers and come under their makers' own terms.
