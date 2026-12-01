# Module 6: Python Automation

Security work is full of repetitive jobs: running the same tools, copying results from one to the next and cleaning up the output. This module is about using Python to turn those jobs into scripts that run the same way every time. Its first hands on project is a script that finds the subdomains of a domain and checks which of them are live.

## Projects in this module

| Project | What it is |
|---|---|
| [6.1 Subdomain Recon Automation](6.1-subdomain-recon-automation/report.md) | A Python script that finds subdomains with subfinder, checks which ones are live with httpx and can send a summary to Discord, with the full build documented step by step |

More projects will be added here as I complete them.

## The key ideas in plain language

**Automation.** Automation means letting a program do a routine job for you. A script follows the same steps in the same order every time, so the result does not depend on who runs it or how tired they are.

**Reconnaissance.** Reconnaissance means learning what exists before deciding what to protect or test. A common first question is: what web addresses does this organization have? Passive reconnaissance gathers information from public sources without contacting the target. Active reconnaissance sends requests to the target to see how it responds.

**Subdomain.** A subdomain is a web address that sits under a main domain. If `example.com` is the main domain, then `shop.example.com` and `test.example.com` are subdomains. Forgotten or poorly protected subdomains are an easy way in for attackers, and nobody can protect what they do not know about.

**Script and command line options.** A script is a text file of instructions that Python runs from top to bottom. Command line options are the extra words typed after the command, such as `-d vulnweb.com`, that tell the script what to work on without changing its code.

**Running other tools from Python.** Python can start another program, wait for it to finish and read what it printed. This lets one script combine several tools, so the output of one becomes the input of the next.

**Environment variable.** An environment variable is a named setting held by the terminal session. Programs can read it, but it is not written in the code, which makes it a good home for secrets.

**Webhook.** A webhook is a private web address that lets a program post a message into a channel, such as Discord. It is a simple way to be told when a long task has finished without watching the screen.

**Return code.** Every program finishes with a number. A return code of 0 means success and any other number means something went wrong, so a script can tell whether a tool did its job.

**How the pieces work together.**

1. You type one command with a domain.
2. Python checks that the domain looks valid and that the tools are installed.
3. Python asks subfinder for the subdomains of that domain and saves them.
4. Python asks httpx which of those names answer as live websites.
5. Python cleans the results, saves them and prints a summary.
6. If a webhook is set, Python also sends the summary to Discord.

**subfinder and httpx on Kali Linux.** subfinder finds subdomain names from public sources such as certificate records, without attacking the target. httpx sends a small web request to each name and keeps only the ones that answer. On Kali Linux the httpx tool from ProjectDiscovery is installed as `httpx-toolkit`, because a package simply called `httpx` is a different, Python based tool.

## Security basics

Automation makes work faster, and it also makes mistakes and misuse faster, so safe habits start with the very first script.

* **Permission first.** Only run these tools against domains you own or have written permission to test. Finding subdomains from public sources is quiet, but probing hosts still sends requests to them. This module uses vulnweb.com, a practice site that exists for security learning.
* **Command injection** is when an attacker types extra instructions into a field that a program passes to the system. Checking input before using it, and handing commands to the system as separate pieces instead of one long text, prevents it.
* **Protecting secrets.** A webhook address works like a password, because anyone who holds it can post to the channel. It never belongs in code, screenshots or a public repository.
* **Failing safely.** A good script checks that its tools exist, explains problems in plain language and never prints secrets in an error message.
* **Results are snapshots.** Public sources change, so a scan shows what was visible at one moment and should be recorded with its date.

## Tools used

Kali Linux running in VirtualBox, subfinder, httpx toolkit, Python 3, the nano editor, curl for checking results, and a Discord webhook for alerts.
