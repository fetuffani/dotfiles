# dotfiles

zsh + oh-my-zsh + starship (Catppuccin Macchiato). Run `./install.sh` to install or sync (pulls, updates omz, plugins and starship, re-links).

On a new server:

    wget -qO- https://raw.githubusercontent.com/fetuffani/dotfiles/main/install.sh | bash

To sync later: `~/dotfiles/install.sh` (after `git push` from the other machine).

Recommended font: **CommitMono Nerd Font Mono**, set in the terminal you connect from (client side). Download: https://www.nerdfonts.com/font-downloads

Also set the terminal colors to Catppuccin Macchiato (client side).

Machine-specific config and secrets go in `~/.zshrc.local` (untracked).

`tmux` (alias para `bin/tmx`) abre um gerenciador TUI de sessões: Enter entra, `r` renomeia, `n` cria, `d` mata. Com argumentos (`tmux ls`, `tmux new -s x`) repassa ao tmux real.

O shell avisa se há commits novos no GitHub (checa 1x por dia em background; não atualiza sozinho, rode `~/dotfiles/install.sh`).

## Statusline (Claude Code e Codex)

`statusline/claude/` e `statusline/codex/` sao linkados por `install.sh` em `~/.claude` e `~/.codex`. O `install.sh` NAO edita os arquivos de config da ferramenta, entao ative uma vez por maquina:

- Claude Code, em `~/.claude/settings.json`: `"statusLine": {"type": "command", "command": "sh ~/.claude/statusline-command.sh"}`
- Codex, em `~/.codex/config.toml`:

      [mcp_servers.my-statusline]
      command = "/usr/bin/python3"
      args = ["-u", "/home/<user>/.codex/statusline.py"]

      [tui]
      status_line_provider = { server = "my-statusline", tool = "statusline" }

O total acumulado do Claude e estimado dos transcripts em `~/.claude/projects` (so o que ainda existe la), com precos de https://platform.claude.com/docs/en/about-claude/pricing. Atualize a tabela `P` em `statusline-usage.py` quando sairem modelos novos.
