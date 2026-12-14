path+=(~/.cargo/bin ~/.local/bin)

export XDG_CONFIG_HOME="$HOME/.config"
export EDITOR=nvim
export VISUAL=nvim
export MANPAGER="nvim +Man!"
export FZF_DEFAULT_OPTS="\
--color=bg+:#363847
--color=spinner:#f5e0dc
--color=hl:#f38ba8
--color=fg:#cdd6f4
--color=header:#f38ba8
--color=info:#cba6f7
--color=pointer:#f5e0dc
--color=marker:#b4befe
--color=fg+:#cdd6f4
--color=prompt:#cba6f7
--color=hl+:#f38ba8
--color=selected-bg:#45475a
--color=border:#313244"
export EZA_COLORS="ur=2:uw=2:ux=2:ue=2:gr=2:gw=2:gx=2:tr=2:tw=2:tx=2:su=2:sf=2:xa=2:sn=2:sb=2:df=2:ds=2:uu=2:uR=2:un=2:gu=2:gR=2:gn=2:lc=2:lm=2:da=2:in=2:bl=2:hd=2:xx=2:oc=2:sc=2:Sn=2"

[[ -f ~/.zshenv.local ]] && source ~/.zshenv.local
