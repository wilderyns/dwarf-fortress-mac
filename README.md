# Dwarf Fortress — macOS Installer

One-command installer for **Dwarf Fortress** on macOS with Steam Premium graphics, audio, and DFHack.

> Runs DF Classic (free) using the Steam Windows binary under Wine, with all Premium assets pulled from your Steam account.

This is a maintained fork of [ijscott's original repository](https://github.com/ijscott/dwarf-fortress-mac) that I intend to keep up to date with Dwarf Fortress and DFHack. 

## What you get

- ✅ Dwarf Fortress 53.18
- ✅ Steam Premium graphics (graphical tilesets, creature sprites, UI art)
- ✅ Steam Premium audio (full soundtrack, SFX, ambience)
- ✅ DFHack 53.18-r1
- ✅ Double-clickable `Dwarf Fortress.app`
- ✅ Settings → Done works (no crash)

## Requirements

- macOS 12+
- [Homebrew](https://brew.sh)
- [Whisky](https://github.com/Whisky-App/Whisky/releases) — installed and opened at least once
- A Steam account that owns [Dwarf Fortress](https://store.steampowered.com/app/975370/Dwarf_Fortress/)

## Versions

The repository uses Github Actions to automatically update the script when a new Dwarf Fortess or DFHack release is available which is tagged as prerelease and 'untested' until I get around to testing it. Release tags follow the format df{DF-VERSION}_dfh{DFHACK-VERSION}_sv{SCRIPT-VERSION}. _untested is appended to the end after every automated change until I get around to checking if everything works.

Of course you can manually specify the release you download by changing the ```DF_VERSION``` and ```DFHACK_VERSION``` variables in the script.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/wilderyns/dwarf-fortress-mac/main/install.sh | bash
```

Or clone and run:

```bash
git clone https://github.com/wilderyns/dwarf-fortress-mac.git
bash dwarf-fortress-mac/install.sh
```

The installer will:

1. Check prerequisites (Homebrew, SteamCMD, Whisky)
2. Download DF Classic base files from bay12games.com
3. Prompt for your Steam login to download Premium content (~1 GB)
4. Set up a Wine bottle with DXVK
5. Install DFHack
6. Patch audio/graphics configuration
7. Create `~/Applications/Dwarf Fortress.app`
8. Verify everything installed correctly

## Options

```bash
# Install to a custom directory
INSTALL_DIR=~/Games/DwarfFortress bash install.sh
```

The app always installs to `~/Applications/Dwarf Fortress.app`.

## How it works

DF Classic and DF Steam share the same codebase but the Classic binary ships without Premium assets. This installer:

- Uses the **Steam Windows binary** (downloaded via SteamCMD) which has the full audio/graphics engine
- Downloads Premium asset depots from Steam (requires your account)
- Runs everything under [Whisky](https://github.com/Whisky-App/Whisky)'s Wine with DXVK (D3D11 → Metal)
- Stubs out two Wine DLLs (`msvcp140_atomic_wait.dll`, `steam_api64.dll`) that Wine 7.7 doesn't implement correctly

## Troubleshooting

**Game doesn't launch:** Check `/tmp/df_launch.log` for Wine errors.

**Black title screen:** Make sure Whisky has been opened at least once so Wine libraries are downloaded.

**No audio:** Go to Settings → Sound in-game and confirm volumes are set. First launch may take a moment for DXVK shader compilation.

**Settings → Done crashes:** The installer patches this automatically. If it recurs, re-run the installer.

## Changes from ijscott/dwarf-fortress-mac

- Version updates
- Added DFHack with DFHack console disabled to prevent an additional taskbar window
- Added a Dwarf Fortress app icon as base64 in the install script which is written to the app bundle
- Removed --no-quarantine flag from Homebrew as it's now removed following Homebrew/brew#20755 and Homebrew/brew#20973
- [Fixed wine bottle check](https://github.com/wilderyns/dwarf-fortress-mac/commit/2b664c8e7d0149c2a36aaed8688502f1ca3edbd8)

## Legal

You must own Dwarf Fortress on Steam. This installer downloads content you're licensed to use — it doesn't redistribute any game files.

Dwarf Fortress is © Bay 12 Games.
