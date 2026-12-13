#!/usr/bin/env python3
import os
import re
import select
import signal
import subprocess
import sys
import termios
from time import sleep, time
from random import randint
import tty
import mpv

# vars
MUSIC_DIR=os.path.expanduser("~/.local/share/vixen_radio")
player=None
loopback_process=None
last_action="Ready"
use_banner=False
show_verity=False
ftext_cmd_1="figlet"
current_song=""
vmic=False
header=r"""
           ▄█                                                                          █▄   ▄█
          ▀▓▓▌                                                                        ▐▓▓▀ ▀▓▓▌
  ▄   ▄█    ▀       ▄▄     ▄▄       ▄▄      ▄█  ▄▄▄         ▄█  ▄▄▄     ▄██▄ ▄     ▄  ▐▒▌    ▀         ▄▄
▄█░▌ ▀▓▓▌ ▄▄▄▄    ▀▒░▀▀▄ ▄▀▀░▒▀   ▄▀▀░▒█▄  ▀▓▓▌▀ ▀▓▌       ▀▓▓▌▀ ▀▒▀   ▄▀ ▀███▄  ▄▓█▀▄▐░▌  ▄▄▄▄      ▄▀▓░▀▄
 ░▒   ▐▒▌ ▀▀░▓█▄      ▐▓█▓▌     ▄█▓▌   ▀▄▄  ▐▒▌  ▐▒▌        ▐▒▌  ▀   ▄█▓▌  ▐▓▌  ▐▒▒   ▐█▌  ▀▀░▓█▄  ▄█▓▌  ▐▓▓▄
 ▒▓   ▐░▌  ▐█▓▀▓▌     ▐▒▓▒▌      ▓▒▌  ▄░▒▀  ▐▌   ▐▒▌        ▐▌        ▓▒▌  ▐▌   ░░▌   ▐█▌   ▐█▓▀▓▌  ▓▒▌  ▐░░
 ▓▌   ▐ ▌  ▐█▒▄▀▌      ░▒░       ▒░  ▓▒▀    ▐ ▌  ▐ ▌        ▐ ▌       ▒░   ▐░▌    ▌   ▐█▌   ▐█▒▄▀▌  ▒░    ░░
▐▀    ▐░▌  ▄░░▄▀       ▐░▌       ░▌         ▐░▌  ▐░▌        ▐░▌       ░▌   ▐▒▌  ░░▌   ▐░▌   ▄░░▄▀   ░▌    ▐▒
 ▀▄  ▄▒░  ▌▐▒░▄   ▄    ▄░▄    ▄ ▄░▄    ▄    ▐▒▓▄ ▐▒▓▄       ▐▒▓▄     ▄░▄   ▐▓▌  ▐▒▒▄  ▓▒▌  ▌▐▒░▄   ▄░▄    ▄▓▄
   ▀▒▓▀    ■▓▀     ▀▓▒░▀▀▀░▒▓▀   ▀▀░▒▓▀      ▓▀   ▓▀         ▓▀       ▀▀░▒▓█▀█▀  ▀▓▓█▄▀▓█▄  ■▓▀     ▀▀░▒▓█▀▀     v4.1.3
                                                                                   ▀▀ ▀
""" + "\n"
verity="""
                    \033[33m*****************
               ******               ******
           ****                           ****
        ****                                 ***
      ***                                       ***
     **           \033[0m***               ***           \033[33m**
   **           \033[0m*******           *******          \033[33m***
  **            \033[0m*******           *******            \033[33m**
 **             \033[0m*******           *******             \033[33m**
 **               \033[0m***               ***               \033[33m**
**                                                     **
**       \033[0m*                                     *       \033[33m**
**      \033[0m**                                     **      \033[33m**
 **   \033[0m****                                     ****   \033[33m**
 **      \033[0m**                                   **      \033[33m**
  **       \033[0m***                             ***       \033[33m**
   ***       \033[0m****                       ****       \033[33m***
     **         \033[0m******             ******         \033[33m**
      ***            \033[0m***************            \033[33m***
        ****                                 ****
           ****                           ****
               ******               ******
                    *****************
""" + "\033[0m\n"

help_text=r"""
           ▄█                                                                          █▄   ▄█
          ▀▓▓▌                                                                        ▐▓▓▀ ▀▓▓▌
  ▄   ▄█    ▀       ▄▄     ▄▄       ▄▄      ▄█  ▄▄▄         ▄█  ▄▄▄     ▄██▄ ▄     ▄  ▐▒▌    ▀         ▄▄
▄█░▌ ▀▓▓▌ ▄▄▄▄    ▀▒░▀▀▄ ▄▀▀░▒▀   ▄▀▀░▒█▄  ▀▓▓▌▀ ▀▓▌       ▀▓▓▌▀ ▀▒▀   ▄▀ ▀███▄  ▄▓█▀▄▐░▌  ▄▄▄▄      ▄▀▓░▀▄
 ░▒   ▐▒▌ ▀▀░▓█▄      ▐▓█▓▌     ▄█▓▌   ▀▄▄  ▐▒▌  ▐▒▌        ▐▒▌  ▀   ▄█▓▌  ▐▓▌  ▐▒▒   ▐█▌  ▀▀░▓█▄  ▄█▓▌  ▐▓▓▄
 ▒▓   ▐░▌  ▐█▓▀▓▌     ▐▒▓▒▌      ▓▒▌  ▄░▒▀  ▐▌   ▐▒▌        ▐▌        ▓▒▌  ▐▌   ░░▌   ▐█▌   ▐█▓▀▓▌  ▓▒▌  ▐░░
 ▓▌   ▐ ▌  ▐█▒▄▀▌      ░▒░       ▒░  ▓▒▀    ▐ ▌  ▐ ▌        ▐ ▌       ▒░   ▐░▌    ▌   ▐█▌   ▐█▒▄▀▌  ▒░    ░░
▐▀    ▐░▌  ▄░░▄▀       ▐░▌       ░▌         ▐░▌  ▐░▌        ▐░▌       ░▌   ▐▒▌  ░░▌   ▐░▌   ▄░░▄▀   ░▌    ▐▒
 ▀▄  ▄▒░  ▌▐▒░▄   ▄    ▄░▄    ▄ ▄░▄    ▄    ▐▒▓▄ ▐▒▓▄       ▐▒▓▄     ▄░▄   ▐▓▌  ▐▒▒▄  ▓▒▌  ▌▐▒░▄   ▄░▄    ▄▓▄    version: 4.1.3
   ▀▒▓▀    ■▓▀     ▀▓▒░▀▀▀░▒▓▀   ▀▀░▒▓▀      ▓▀   ▓▀         ▓▀       ▀▀░▒▓█▀█▀  ▀▓▓█▄▀▓█▄  ■▓▀     ▀▀░▒▓█▀▀      by vixen.dll
                                                                                   ▀▀ ▀
 /‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾\
|requirements:                       |
|\_|mpv               (python module)|
|  |mpv                     (program)|
|  |figlet                  (program)|
|  |\_|alternative:                  |
|  |__|\_|banner            (program)|
|  |pw-loopback             (program)|
 \__________________________________/

 /‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾\
|usage:                  |
|\_|vixen_radio [options]|
 \______________________/

 /‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾\
|options:                             |
|\_|-h ; --help:                      |
|  |\_|displays this help message     |
|  |__|like dude you already knew this|
|  |                                  |
|  |-c ; --christmas:                 |
|  |\_|displays the christmas banner  |
|  |__|for when u feel jolly          |
|  |                                  |
|  |-b ; --banner:                    |
|  |\_|uses banner for the song titles|
|  |  |n "now playing:" instead of    |
|  |__|figlet like normal             |
|  |                                  |
|  |-v ; --virt-mic:                  |
|  |\_|puts up a virtual mic using    |
|  |  |pw-loopback so u can play      |
|  |  |audio into it, its kinda       |
|  |__|the og use of the program      |
|  |                                  |
|  |-V ; --verity:                    |
|  |\_|hey                            |
|  |  |its me                         |
|  |__|its verity                     |
 \___________________________________/
""" + "\n"

christmas_header=r"""
           ▄█                                                                          █▄   ▄█
          ▀▓▓▌                                                                        ▐▓▓▀ ▀▓▓▌
  ▄   ▄█    ▀       ▄▄     ▄▄       ▄▄      ▄█  ▄▄▄         ▄█  ▄▄▄     ▄██▄ ▄     ▄  ▐▒▌    ▀         ▄▄                                                                                          ,
▄█░▌ ▀▓▓▌ ▄▄▄▄    ▀▒░▀▀▄ ▄▀▀░▒▀   ▄▀▀░▒█▄  ▀▓▓▌▀ ▀▓▌       ▀▓▓▌▀ ▀▒▀   ▄▀ ▀███▄  ▄▓█▀▄▐░▌  ▄▄▄▄      ▄▀▓░▀▄                                                                                      _/^\_
 ░▒   ▐▒▌ ▀▀░▓█▄      ▐▓█▓▌     ▄█▓▌   ▀▄▄  ▐▒▌  ▐▒▌        ▐▒▌  ▀   ▄█▓▌  ▐▓▌  ▐▒▒   ▐█▌  ▀▀░▓█▄  ▄█▓▌  ▐▓▓▄                                                                                   <     >
 ▒▓   ▐░▌  ▐█▓▀▓▌     ▐▒▓▒▌      ▓▒▌  ▄░▒▀  ▐▌   ▐▒▌        ▐▌        ▓▒▌  ▐▌   ░░▌   ▐█▌   ▐█▓▀▓▌  ▓▒▌  ▐░░                                                                                     /.-.\
 ▓▌   ▐ ▌  ▐█▒▄▀▌      ░▒░       ▒░  ▓▒▀    ▐ ▌  ▐ ▌        ▐ ▌       ▒░   ▐░▌    ▌   ▐█▌   ▐█▒▄▀▌  ▒░    ░░                                                                                     `/&\`   t
▐▀    ▐░▌  ▄░░▄▀       ▐░▌       ░▌         ▐░▌  ▐░▌        ▐░▌       ░▌   ▐▒▌  ░░▌   ▐░▌   ▄░░▄▀   ░▌    ▐▒                                                                                    ,@.*;@,   r
 ▀▄  ▄▒░  ▌▐▒░▄   ▄    ▄░▄    ▄ ▄░▄    ▄    ▐▒▓▄ ▐▒▓▄       ▐▒▓▄     ▄░▄   ▐▓▌  ▐▒▒▄  ▓▒▌  ▌▐▒░▄   ▄░▄    ▄▓▄                                                                                  /_o.I %_\   e
   ▀▒▓▀    ■▓▀     ▀▓▒░▀▀▀░▒▓▀   ▀▀░▒▓▀      ▓▀   ▓▀         ▓▀       ▀▀░▒▓█▀█▀  ▀▓▓█▄▀▓█▄  ■▓▀     ▀▀░▒▓█▀▀     v4.1.3                                                                       (`'--:o(_@;   e
                                                                                   ▀▀ ▀                                                                                                      /`;--.,__ `')
                                                                                                                                                                                            ;@`o % O,*`'`&\  b
                                                                                  _..._                                                                                   ___              (`'--)_@ ;o %'()\  y
                                                                               .-'_..._''.                                                                             .'/   \             /`;--._`''--._O'@;
 __  __   ___         __.....__                                              .' .'      '.\  .                 .--.                 __  __   ___                      / /     \           /&*,()~o`;-.,_ `""`)  joan
|  |/  `.'   `.   .-''         '.                 .-.          .-           / .'           .'|                 |__|                |  |/  `.'   `.                    | |     |           /`,@ ;+& () o*`;-';\   g.
|   .-.  .-.   ' /     .-''"'-.  `. .-,.--. .-,.--.\ \        / /          . '            <  |         .-,.--. .--.            .|  |   .-.  .-.   '                   | |     |          (`""--.,_0 +% @' &()\    stark
|  |  |  |  |  |/     /________\   \|  .-. ||  .-. |\ \      / /           | |             | |         |  .-. ||  |          .' |_ |  |  |  |  |  |    __             |/`.   .'          /-.,_    ``''--....-'`)   :D
|  |  |  |  |  ||                  || |  | || |  | | \ \    / /            | |             | | .'''-.  | |  | ||  |     _  .'     ||  |  |  |  |  | .:--.'.         _  `.|   |           /@%;o`:;'--,.__   __.'\
|  |  |  |  |  |\    .-------------'| |  | || |  | |  \ \  / /             . '             | |/.'''. \ | |  | ||  |   .' |'--.  .-'|  |  |  |  |  |/ |   \ |      .' |  ||___|          ;*,&(); @ % &^;~`"`o;@();
|  |  |  |  |  | \    '-.____...---.| |  '- | |  '-    \ `  /               \ '.          .|  /    | | | |  '- |  |  .   | / |  |  |  |  |  |  |  |`" __ | |     .   | /|/___/          /(); o^~; & ().o@*&`;&%O\
|__|  |__|  |__|  `.             .' | |     | |         \  /                 '. `._____.-'/| |     | | | |     |__|.'.'| |// |  |  |__|  |__|  |__| .'.''| |   .'.'| |//.'.--.          `"="==""==,,,.,="=="==="`
                    `''-...... -'   | |     | |         / /                    `-.______ / | |     | | | |       .'.'.-'  /  |  '.'                / /   | |_.'.'.-'  /| |    |      __.----...-''#####---...___...-----._
                                    |_|     |_|     |`-' /                              `  | '.    | '.|_|       .'   \_.'   |   /                 \ \._,\ '/.'   \_.' \_\    /    '`            `^^^^^`
                                                     '..'                                  '---'   '---'                     `'-'                   `--'  `"            `''--'
""" + "\n"

# parse args
for _, arg in enumerate(sys.argv[1:]):
    match arg:
        case "-h" | "--help":
            print(help_text)
            sys.exit(0)
        case "-c" | "--christmas":
            header=christmas_header
            if randint(0, 99) == 0:
                MUSIC_DIR=os.path.expanduser("~/.local/share/vixen_radio/jschlatt")
        case "-b" | "--banner":
            use_banner=True
            ftext_cmd_1="banner"
        case "-v" | "--virt-mic":
            vmic=True
        case "-V" | "--verity":
            show_verity=True
        case _:
            print(f"unknown option: {arg} (use -h or --help)", flush=True)
            sys.exit(1)

# i just realized i lwk gave this func a shit name but im too lazy to rename it
def buildSongCmd(song_title: str) -> list[str]:
    if song_title.startswith("-"):
        song_title=" " + song_title
    if use_banner:
        return ["banner", "-f", "big", song_title[:45]]
    return ["figlet", "-f", "big", "-w", "300", song_title[:60]]


# saving terminal settings
if not sys.stdin.isatty():
    print("error: stdin is not a terminal!", flush=True)
    sys.exit(1)
fd=sys.stdin.fileno()
old_settings=termios.tcgetattr(fd)

if not os.path.exists(MUSIC_DIR):
    print(f"error: directory '{MUSIC_DIR}' does not exist!", flush=True)
    sys.exit(1)

songs=sorted([
    os.path.join(MUSIC_DIR, f)
    for f in os.listdir(MUSIC_DIR)
    if f.lower().endswith((".mp3", ".flac", ".wav", ".ogg", ".m4a"))
])

# verity only plays from the verity folder, so theres genuinely no point in checking
if not songs and not show_verity:
    print(f"no valid audio files found in {MUSIC_DIR}", flush=True)
    sys.exit(1)

if vmic:
    print("starting vmic...", flush=True)
    try:
        loopback_process=subprocess.Popen((
            "pw-loopback",
            "-m", "[ FL FR ]",
            "--capture-props=media.class=Audio/Sink node.name=vixen_radio_sink node.description=\"vixen_radio_sink\" audio.format=S16LE audio.rate=48000 audio.channels=2 clock.rate=48000",
            "--playback-props=media.class=Audio/Source node.name=vixen_radio_mic node.description=\"vixen_radio_mic\" audio.format=S16LE audio.rate=48000 audio.channels=2 clock.rate=48000 node.passthrough=false",
        ))
    except FileNotFoundError:
        print("error: pw-loopback not found!", flush=True)
        sys.exit(1)
    sleep(1)
    if loopback_process.poll() is not None:
        print("error: pw-loopback exited early!", flush=True)
        sys.exit(1)


def formatTime(seconds):
    if not seconds or seconds < 0:
        return "0:00"
    m=int(seconds // 60)
    s=int(seconds % 60)
    return f"{m}:{s:02d}"


def readKey() -> list[str]:
    # reading from stdin specifically for numpad esc codes
    # returns a list because fast presses can arrive as several esc codes at once
    if select.select([sys.stdin], [], [], 0.5)[0]:
        try:
            raw=os.read(fd, 64).decode("utf-8", errors="ignore")
            return re.findall(r"\x1b\[[0-9;]*[A-Za-z~]|\x1bO[A-Za-z]|.", raw, re.S)
        except Exception:
            return []
    return []


def runFtext(cmd: list[str], fallback: str) -> str:
    # falls back to plain text if figlet/banner is missing or fails
    try:
        result=subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
        )
    except OSError:
        return fallback
    return result.stdout if result.returncode == 0 else fallback


def initPlayer():
    # video=False so cover art doesnt open a window
    if vmic:
        return mpv.MPV(
            audio_device="pulse/vixen_radio_sink",
            terminal=False,
            video=False,
        )
    return mpv.MPV(
        terminal=False,
        video=False,
    )


def draw(text: str):
    # erase to end of line before every newline
    sys.stdout.write(text.replace("\n", "\033[K\n"))


def handleSignal(signum, frame):
    # so kill/closing the terminal still goes through the cleanup
    raise KeyboardInterrupt


unmapped_time=0

signal.signal(signal.SIGTERM, handleSignal)
signal.signal(signal.SIGHUP, handleSignal)

try:
    # very tea
    if not show_verity:
        # init mpv
        player=initPlayer()
        player.loop_playlist="inf"

        # play() actually starts the first song, setting playlist_pos on an idle player doesnt
        player.play(songs[0])
        for song in songs[1:]:
            player.playlist_append(song)
        last_action="playing"

        # make the terminal capture keys instantly
        tty.setcbreak(fd)

        # alt buffer layer
        sys.stdout.write("\033[?1049h")
        sys.stdout.write("\033[2J")  # clear terminal
        sys.stdout.flush()

        last_song=""
        cached_ascii_1="now playing:"
        cached_ascii_2="loading..."

        # the rendering part
        while True:
            for key in readKey():
                if "\x03" in key:  # ctrl+c
                    raise KeyboardInterrupt

                if player:
                    try:
                        if key in ("\x1b[F", "\x1bOF", "\x1b[4~", "1"):
                            player.command("cycle", "pause")
                            last_action="paused" if player.pause else "playing"
                        elif key in ("\x1b[B", "\x1bOB", "2"):
                            player.command("playlist-prev")
                            last_action="prev"
                        elif key in ("\x1b[6~", "3"):
                            player.command("playlist-next")
                            last_action="next"
                        elif key in ("\x1b[D", "\x1bOD", "4"):
                            player.command("seek", -10, "relative")
                            last_action="-10s"
                        elif key in ("\x1b[E", "\x1bOE", "5"):
                            player.command("seek", 10, "relative")
                            last_action="+10s"
                        else:
                            last_action=f"unmapped key: {repr(key)}"
                            unmapped_time=time()
                    except Exception as e:
                        last_action=f"Error: {e}"

            # unmapped key message goes away after 3 seconds
            if player and last_action.startswith("unmapped") and time() - unmapped_time >= 3:
                last_action="paused" if player.pause else "playing"

            sys.stdout.write("\033[H")

            # title
            draw(header)

            try:
                current_path=player.filename or ""
                current_song_full=os.path.basename(current_path)
                current_song=os.path.splitext(current_song_full)[0]

                if current_song and current_song != last_song:
                    last_song=current_song

                    cached_ascii_1=runFtext([ftext_cmd_1, "-f", "big", "now playing:"], "now playing:")
                    cached_ascii_2=runFtext(buildSongCmd(current_song), current_song)

                draw(f"{cached_ascii_1}\n{cached_ascii_2}\n")
                draw("\n<" + "=" * 50 + ">\n\n")

                pos_str=formatTime(player.time_pos or 0)
                dur_str=formatTime(player.duration or 0)
                draw(f"   playback      : ({pos_str} / {dur_str})\n")
            except Exception:
                draw("   playback      : (0:00 / 0:00)\n")

            draw(f"   tracks loaded : {len(songs)}\n")
            draw(f"   status        : {last_action}\n")
            draw("\n<" + "=" * 50 + ">\n\n")
            draw(" [ numpad1 (>/=)  |  numpad2 (<-)  |  numpad3 (->)  |  numpad4 (< 10s)  |  numpad5 (> 10s) ]\n")
            draw("   (press ctrl+c to exit)\n")
            sys.stdout.write("\033[J")  # clear anything left below
            sys.stdout.flush()
    else: # hey, its me, its verity
        # alt buffer layer
        player=initPlayer()
        sys.stdout.write("\033[?1049h")
        sys.stdout.write("\033[2J")  # clear terminal
        sys.stdout.flush()
        sys.stdout.write(verity)
        sys.stdout.flush()
        sleep(3)
        if randint(0, 99) == 0: # 1/100
            player.play(os.path.expanduser("~/.local/share/vixen_radio/verity/lord_verity.mp3"))
        else:
            player.play(os.path.expanduser("~/.local/share/vixen_radio/verity/verity.mp3"))
        player.wait_for_playback()
        raise KeyboardInterrupt('very tea')


except KeyboardInterrupt:
    pass

finally:
    termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    sys.stdout.write("\033[?1049l")
    sys.stdout.flush()

    print("cleaning up...", flush=True)
    if player:
        try:
            player.terminate()
        except Exception:
            pass

    if loopback_process is not None and loopback_process.poll() is None:
        loopback_process.terminate()
        try:
            loopback_process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            loopback_process.kill()

    print("cleanup complete!", flush=True)
# mfs scroll down to the bottom of the script only to be greeted by the shit slinging rapist from o block
