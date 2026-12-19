# dotfiles

zsh + oh-my-zsh + starship (Catppuccin Macchiato). Run `./install.sh` to install or sync (pulls, updates omz, plugins and starship, re-links).

On a new server:

    wget -qO- https://raw.githubusercontent.com/fetuffani/dotfiles/main/install.sh | bash

To sync later: `~/dotfiles/install.sh` (after `git push` from the other machine).

Em máquinas com interface gráfica, o `install.sh` instala a **CommitMono Nerd Font** e, se ainda não houver configuração, cria a do Tabby com a fonte e as cores Catppuccin Macchiato. Em outros terminais, ajuste fonte e cores no cliente.

Machine-specific config and secrets go in `~/.zshrc.local` (untracked).

`tmux` (alias para `bin/tmx`) abre um gerenciador TUI de sessões: Enter entra, `r` renomeia, `n` cria, `d` mata. Com argumentos (`tmux ls`, `tmux new -s x`) repassa ao tmux real.

O shell avisa se há commits novos no GitHub (checa 1x por dia em background; não atualiza sozinho, rode `~/dotfiles/install.sh`).

## Statusline (Claude Code e Codex)

O `install.sh` linka os scripts em `~/.claude` e `~/.codex` e os ativa em `settings.json` e `config.toml`, sem sobrescrever uma configuração existente.

O total acumulado do Claude e estimado dos transcripts em `~/.claude/projects` (so o que ainda existe la), com precos de https://platform.claude.com/docs/en/about-claude/pricing. Atualize a tabela `P` em `statusline-usage.py` quando sairem modelos novos.
