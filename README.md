# vixen_radio
fancy mpv frontend for the terminal

can be used as a way to play music into a virtual mic but its pipewire only bc i'm too lazy to add pulseaudio support

no i don't own the verity song please don't kill me

# flags 
i would consider these better read in the help message

however it was recommended that i should have this
>---
>
>-h or --help:
>
>  displays the help message
>
>---
>
>-c or --christmas:
>
>  uses the christmas header instead
>
>  of the regular one
>
>---
>
>-b or --banner:
>
>  uses the banner program instead
>
>  of figlet
>
>---
>
>-v or --virt-mic:
>
>  enables the virtual microphone
> 
>  which plays audio into a virtual
>  
>  microphone instead of the default
>  
>  pipewire sink
>
>---
>
>-V or --verity:
>
>  it's better shown than explained
>
>---
>
>-d or --directory:
>
>  uses an alternate directory for
>  
>  songs instead of
>  
>  ~/.local/share/vixen_radio
>
>---

# installing 
for installing the program simply go to releases and pick the most recent one

then download install.sh

run "./install.sh" in your downloads folder

and it should be setup 

simply run "vixen_radio" in the terminal to run the program 

# updating
run install.sh with the -u or --upgrade flag

# uninstalling
run install.sh with the -r or --remove flag

# requirements:
the program won't work as intended without these programs

banner often doesn't include certain flags that figlet does for many distros

so figlet is preferred

- mpv python module
- mpv 
- figlet or banner
- pw-loopback
