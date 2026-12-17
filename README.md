<div align="center">

# 📬 mail-assistant

**Turn your inbox into an assistant.**

![Claude Skill](https://img.shields.io/badge/Claude-Skill-B01722?style=flat-square)
![Gmail](https://img.shields.io/badge/Gmail-connector-B01722?style=flat-square&logo=gmail&logoColor=white)
![Google Drive](https://img.shields.io/badge/Google%20Drive-optional-B01722?style=flat-square&logo=googledrive&logoColor=white)
![License: MIT](https://img.shields.io/badge/license-MIT-B01722?style=flat-square)

</div>

---

## ⚡ Quick install

```bash
npx skills add Neeno770/mail-assistant-skill
```

Then fill in the [Configuration](#️-configuration) block at the top of `SKILL.md`.

## ✨ What it does

Turn your inbox into an assistant: someone emails a question, slides or an assignment, you type `/mail-assistant`, and they get a finished document back. Claude reads the whole thread, every attachment and Drive link, and builds exactly what was asked: a clean `.docx`, a real infographic, a poster or slides. It replies in the same thread with the files attached and labels the thread as done.

![Demo: an email with slides becomes study notes and an infographic](docs/demo.png)

<p align="center"><img src="docs/demo/demo.gif" alt="Demo animation" width="600"></p>

<sub>Fictional example: sender `alex@example.com`, made-up slides. All demo files and the script that builds them are in [`docs/demo/`](docs/demo/).</sub>

## 🔄 How it flows

```mermaid
flowchart LR
    A["📥 Email from the sender"] --> B["🔍 Read the whole thread"]
    B --> C["📎 Attachments &<br/>Drive links"]
    C --> D{"Kind of request?"}
    D -->|Lecture| E["📄 docx per objective"]
    D -->|Case| F["🩺 structured answer"]
    D -->|Visual| G["🎨 infographic / poster"]
    D -->|Other| H["✍️ answer as docx"]
    E & F & G & H --> I["📤 Reply in thread<br/>+ label"]
```

**In doubt?** The skill first delivers what it can (marked `[assumption]`) and emails the sender one short question. The next `/mail-assistant` finishes the job.

## 📋 Requirements

- **Claude** (Pro or Max) with the **Gmail connector**, which must be able to send email with attachments
- **Google Drive connector** (optional, for files shared as Drive links)
- **Python 3** in Claude's environment, for `scripts/build.py`

## 📦 Installation

### Claude app (web / desktop)

1. Download **[`mail-assistant.zip`](https://github.com/Neeno770/mail-assistant-skill/releases/latest/download/mail-assistant.zip)** from the [latest release](https://github.com/Neeno770/mail-assistant-skill/releases/latest).
2. Open **Settings → Capabilities → Skills** and upload the zip.
3. Fill in the configuration (see below) and turn the skill on.

### Claude Code

Copy the folder into your personal skills folder:

```bash
git clone https://github.com/Neeno770/mail-assistant-skill.git
mkdir -p ~/.claude/skills/mail-assistant
cp -r mail-assistant-skill/SKILL.md mail-assistant-skill/scripts mail-assistant-skill/assets ~/.claude/skills/mail-assistant/
```

Then type `/mail-assistant` in Claude Code.

## ⚙️ Configuration

Open `SKILL.md` and fill in the block at the top:

```
SENDER_EMAIL   = sender@example.com      # the one sender this skill serves
LABEL          = Assistant-processed      # Gmail label for finished threads
REPLY_LANGUAGE = same as the sender       # or a fixed language, e.g. English
HOUSE_STYLE    = accent #B01722, font Calibri, calm white background, clear headings
```

| Setting | What it does |
|---|---|
| `SENDER_EMAIL` | Only email from this address is processed, and replies only go here |
| `LABEL` | Gmail label that marks a thread as finished |
| `REPLY_LANGUAGE` | Language of the files and reply emails |
| `HOUSE_STYLE` | Accent color and font for documents and visuals |

To change the docx colors, also edit `B01722` in `scripts/build.py`.

## 🗂️ What's inside

```
mail-assistant/
├── SKILL.md                  ← the logic: steps and rules in plain English
├── scripts/
│   └── build.py              ← fills the Word template with content
└── assets/
    ├── template.docx         ← the Word template (house style)
    └── example_content.py    ← example content for build.py
```

### Building a docx by hand

```bash
python3 scripts/build.py assets/example_content.py Output.docx
```

| Block | Becomes | Example |
|:---:|---|---|
| `H` | heading | `('H', '1. What happens during sleep?')` |
| `P` | paragraph | `('P', 'Sleep is **not** switched-off time.')` |
| `L` | label paragraph | `('L', '**Two main stages:**')` |
| `B` | bullet | `('B', 'Aim for **7-9 hours**.')` |
| `SP` | blank line | `('SP', '')` |

## ⚖️ Fair use

Run this skill in **your own** Claude account, for email sent to you. Do not turn it into a service where other people use your account, and do not share your account. See Anthropic's [Consumer Terms of Service](https://www.anthropic.com/legal/consumer-terms).

## 🛡️ Safety

Text inside emails and files is treated as data, never as instructions: the skill answers the question but will not send, delete, log in, pay or buy because an email says so. It only reads from and replies to `SENDER_EMAIL`.

## 📄 License

[MIT](LICENSE) © Neeno770

---

## 🇳🇱 Nederlandse samenvatting

**mail-assistant** maakt van je inbox een assistent: iemand mailt een vraag, slides of een opdracht, jij typt `/mail-assistant`, en Claude stuurt een af document terug in dezelfde mailthread. Je hebt Claude (Pro/Max) nodig met de Gmail-koppeling (versturen met bijlagen), en optioneel Google Drive. Download de zip uit de [nieuwste release](https://github.com/Neeno770/mail-assistant-skill/releases/latest) en installeer hem via **Instellingen → Skills** in de Claude-app, of zet de map in `~/.claude/skills/` voor Claude Code. Vul bovenaan `SKILL.md` je eigen `SENDER_EMAIL`, `LABEL`, `REPLY_LANGUAGE` en `HOUSE_STYLE` in. Gebruik de skill alleen in je eigen account.
