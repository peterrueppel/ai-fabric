# Claude Code auf dem Windows-Laptop (WSL2) – sichere Experimentierumgebung

Stand: Dezember 2026\. Befehle vor dem Ausführen kurz gegen die aktuelle Doku prüfen ([https\://docs.claude.com](https://docs.claude.com) → Claude Code → Setup).

## 0\. Vorab klären

- Erlaubt die Firma Claude Code auf diesem Laptop und mit diesem Account? (IT/Admin fragen)  
- Welche Daten dürfen an Claude gehen? Für die Fabric-Experimente: nur Dummy-/Testdaten.  
- Dein Tarif muss Claude Code enthalten (Pro, Max, Team, Enterprise).

## 1\. WSL2 einrichten

PowerShell als Administrator:

```powershell
wsl --install -d Ubuntu
```

&nbsp;

Neustart, dann Ubuntu öffnen und Benutzer anlegen. Prüfen:

```powershell
wsl -l -v    # VERSION muss 2 sein
```

&nbsp;

## 2\. Projekt NUR im Linux-Dateisystem anlegen

```sh
mkdir -p ~/ai-fabric && cd ~/ai-fabric
git init
```

Nicht unter `/mnt/c/...` arbeiten: Dort liegen deine Windows-Dateien (Firmendaten, Profile). Zusätzlich verhindert das Mounten von Windows-Laufwerken in WSL die Sichtbarkeit: in `/etc/wsl.conf`

```ini
[automount]
enabled = false
[interop]
enabled = false
appendWindowsPath = false
```

&nbsp;

Danach in PowerShell `wsl --shutdown` und WSL neu starten. Dann kann Claude weder Windows-Dateien lesen noch Windows-Programme starten.

## 3\. Claude Code installieren und anmelden

In der Ubuntu-Shell (Installationsweg laut aktueller Doku, z. B. Install-Skript oder npm):

```sh
curl -fsSL https://claude.ai/install.sh | bash
claude
```

Im Programm `/login` und den Account wählen. Falls ein Firmenaccount vorgesehen ist, diesen nehmen.

## 4\. Restriktive Einstellungen

Die Datei `claude-settings.json` (liegt daneben) nach `~/ai-fabric/.claude/settings.json` kopieren:

```sh
mkdir -p ~/ai-fabric/.claude
cp /pfad/zu/claude-settings.json ~/ai-fabric/.claude/settings.json
```

Was sie tut:

- Standardmodus: Claude fragt bei Änderungen nach.  
- Erlaubt ohne Rückfrage nur Lesen und harmlose git-Befehle.  
- `git commit` und `git push` fragen immer nach.  
- Gesperrt: Secrets (`.env`, `~/.ssh`, `~/.aws`, `~/.kube`), Netzwerk-Tools (curl, wget, ssh, scp), `sudo`, `rm -rf`, `kubectl`, `helm`, `terraform`.

Zusätzlich in der Doku nach der Sandbox-Funktion (`/sandbox`) suchen und aktivieren, falls verfügbar: Sie begrenzt Dateisystem- und Netzwerkzugriff von Bash-Befehlen auf OS-Ebene.

## 5\. Goldene Regeln

1. Keine Firmen-Credentials, keine VPN-Sitzung, keine produktiven API-Keys in WSL.  
2. Nie den Modus „alle Berechtigungen überspringen“ verwenden.  
3. Alles in Git, häufig committen, so ist alles zurückrollbar.  
4. Eigene API-Keys für Tests mit Ausgabenlimit versehen.  
5. Neue Tools/MCP-Server erst nach Prüfung freigeben.

## 6\. Ausbaustufen

- **Dev-Container / Podman in WSL2:** Jeder Agent läuft in eigenem Container mit nur den nötigen Mounts.  
- **Egress-Proxy mit Allowlist:** Nur api.anthropic.com und freigegebene Hosts sind erreichbar.  
- **Mehrere Agenten:** Jeder bekommt ein eigenes Arbeitsverzeichnis und ein eigenes Repo/Branch.