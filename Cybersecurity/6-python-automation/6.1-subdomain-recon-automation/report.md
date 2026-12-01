# 6.1 Subdomain Recon Automation: A Python Project

[Back to Module 6 notes](../README.md)

## Summary

In this project I built a Python script that automates the first two jobs of security reconnaissance. Given a domain, it uses subfinder to list the subdomains found in public sources and saves them to a file named after the domain. It then uses httpx to check which of those names answer as live websites and saves them to a second file. It takes the domain and an output folder from the command line, prints progress as it works, checks its own input, handles errors without crashing, and can send a short summary to Discord.

I tested it on vulnweb.com, a practice site that exists for security learning. I first ran both tools by hand to learn what they return, then ran the script and tried to break it with invalid domains, a missing tool and a folder it was not allowed to write to. The main challenge was a bug that testing exposed. Running the script twice into the same folder doubled the list from 519 to 1038 lines, because subfinder adds to an existing output file. A line count also showed that only 1009 of those lines were unique, which revealed that subfinder's list can change noticeably between runs. I fixed the bug by letting the script write the file itself, so every run starts fresh. I also confirmed that only 3 of about 518 names were live before trusting that result.

## What the project does

| Stage | What it means | How it is done in this project |
|---|---|---|
| Find | List the subdomains of a domain | subfinder, with results saved to `<domain>.txt` |
| Check | Keep only the names that answer as live websites | httpx, with results saved to `<domain>_live.txt` |
| Clean | Remove blank lines, repeats and web address prefixes | Python loops in the script |
| Report | Show progress and a summary, and send an alert | Printed messages and an optional Discord message |

The script does not test for weaknesses. It only lists names and checks which ones respond. Comparing today's results with an earlier scan is the first item on my improvement list at the end of this report.

## Environment

| Item | Detail |
|---|---|
| Operating system | Kali Linux in a VirtualBox virtual machine |
| Subdomain tool | subfinder 2.17.0 |
| Probing tool | httpx toolkit 1.9.0 |
| Language | Python 3 |
| Editor | nano in the terminal |
| Alerts | A Discord webhook in a private server |
| Practice target | vulnweb.com |

On Kali Linux the httpx tool from ProjectDiscovery is installed as `httpx-toolkit`. A package simply named `httpx` is a different, Python based tool, so the script always calls the toolkit name.

## Step 1: Install and verify the tools

I installed both tools with the package manager and asked each one for its version. They were already up to date, and both answered.

```bash
sudo apt update
sudo apt install -y subfinder httpx-toolkit
subfinder -version
httpx-toolkit -version
```

![Both tools installed and reporting their versions](screenshots/01-tools-installed.png)

## Step 2: Run subfinder by hand

Before writing any code, I ran each tool on its own so I would understand what the script had to automate. Subfinder looks up a domain in public sources and lists the subdomains it finds. The `-silent` option hides the banner and the `-o` option saves the list to a file.

```bash
subfinder -d vulnweb.com -silent -o vulnweb.com.txt
```

It found 518 subdomains. I counted them with `wc -l` and looked at the first ten with `head`.

![Manual subfinder run with the count and the first ten names](screenshots/02-subfinder-manual-run.png)

## Step 3: Run httpx by hand

Finding a name in public records does not mean a website is running there, so the next tool checks which names actually answer. Httpx sends a small web request to each name and keeps the ones that reply.

```bash
httpx-toolkit -l vulnweb.com.txt -silent -o vulnweb.com_live.txt
```

Only 3 of the 518 names were live: `rest`, `testasp` and `testaspnet`. Httpx writes each one with its protocol in front, such as `http://rest.vulnweb.com`, which the script will have to clean up.

![The three live hosts found by httpx](screenshots/03-httpx-live-hosts.png)

## Step 4: Check the result with a second method

A very short live list could mean the tool missed something, so I checked it before trusting it. A second httpx run with a longer wait and retries found the same three hosts.

```bash
httpx-toolkit -l vulnweb.com.txt -silent -timeout 15 -retries 2 -status-code -nc
```

Subfinder had also found `testphp` and `www` under vulnweb.com, but httpx did not mark them live. I tested both directly with curl, a tool that fetches a web page from the command line. Here it throws the page away and prints only the status code.

```bash
curl -s -o /dev/null -w "testphp: %{http_code}\n" --max-time 15 http://testphp.vulnweb.com
curl -s -o /dev/null -w "www: %{http_code}\n" --max-time 15 http://www.vulnweb.com
```

Both returned `000`, which means no reply at all from my machine at that time. That does not prove they are offline for everyone, only that they did not answer here. Two methods agreed, so I trusted the result.

![curl checks returning no reply for the two missing hosts](screenshots/04-verification-check.png)

## Step 5: Build the command line skeleton

The script starts with the options a user types after the command. Python handles these with a built in tool called `argparse`. The domain option is required, and the output folder option has a default.

```python
def parse_arguments():
    """Read the options the user types on the command line."""
    parser = argparse.ArgumentParser(
        description="Find subdomains with subfinder and filter live hosts with httpx."
    )
    parser.add_argument(
        "-d", "--domain",
        required=True,
        help="Target domain, for example vulnweb.com",
    )
    parser.add_argument(
        "-o", "--output",
        default=".",
        help="Folder where result files are saved (default: current folder)",
    )
    return parser.parse_args()
```

I tested it three ways: the automatic help menu, a normal run, and a run with the domain left out, which gives a clean error message instead of a crash.

![The help menu, a normal run and the missing argument error](screenshots/05-script-skeleton.png)

## Step 6: Add subfinder

Next the script learned to run subfinder itself. Python starts another program with a module called `subprocess`. The first version told subfinder to save its own results file.

```python
command = ["subfinder", "-d", domain, "-silent", "-o", output_file]
```

The command is written as a list of separate pieces, not one long piece of text. That way, unusual input can never be read as extra commands, which is how command injection happens. The script also checks that subfinder is installed before it starts, creates the output folder if needed, and uses `-o results` so the files go into a folder called `results`.

![The script running subfinder and saving the results](screenshots/06-subfinder-integrated.png)

## Step 7: Add httpx and find a bug

Then I added httpx. The script runs it on the saved list and cleans what comes back. Each result arrives as a full address, so a loop skips blank lines, removes the `http://` or `https://` part and skips names it has already seen.

```python
command = [
    "httpx-toolkit",
    "-l", subdomain_file,
    "-silent",
    "-nc",
    "-timeout", "15",
    "-retries", "2",
]
```

```python
live_hosts = []
for line in result.stdout.splitlines():
    url = line.strip()
    if not url:
        continue
    host = url.split("://", 1)[-1].split("/")[0]
    if host not in live_hosts:
        live_hosts.append(host)

return sorted(live_hosts)
```

The live result was correct, but the first full run reported 1038 subdomains. That is exactly double the 519 from the run before.

![First full run showing the doubled count of 1038](screenshots/07-first-full-run.png)

To find the cause, I compared the total number of lines in the file with the number of unique lines.

```bash
wc -l results/vulnweb.com.txt
sort -u results/vulnweb.com.txt | wc -l
```

There were 1038 lines but only 1009 unique ones. Subfinder had added the new results to the file left by the earlier run instead of replacing it. If the same names had simply been written twice, the unique count would have been about 519. It was almost double, so the two runs had found mostly different names. That was a second finding: the list from subfinder can change noticeably between runs, even though its size stayed close to 518 or 519 each time. The live hosts stayed the same three throughout.

![Total lines compared with unique lines](screenshots/08-duplicate-check.png)

## Step 8: Fix the bug

The script no longer lets subfinder write the file. It captures what subfinder prints, cleans it and saves the file itself, so every run starts fresh.

```python
command = ["subfinder", "-d", domain, "-silent"]
```

```python
subdomains = []
for line in result.stdout.splitlines():
    name = line.strip().lower()
    if name and name not in subdomains:
        subdomains.append(name)
```

I ran it again into the same `results` folder, which is exactly the situation that caused the bug. This time the file holds 518 lines and 518 unique lines, and the live count is still 3.

![Fixed run with matching total and unique counts](screenshots/09-duplicate-bug-fixed.png)

## Step 9: Strengthen the error handling

A script should not trust whatever is typed after `-d`. I added a check that accepts only text shaped like a real domain, using a regular expression, which is a pattern for matching text.

```python
DOMAIN_PATTERN = re.compile(r"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")
```

```python
def is_valid_domain(domain):
    """Return True only if the text looks like a real domain name."""
    return len(domain) <= 253 and bool(DOMAIN_PATTERN.match(domain))
```

This also blocks names that start with a hyphen, which a tool could mistake for one of its own options. Then I tried to break the script on purpose with four tests.

```bash
python3 subdomain_recon.py -d "not a domain"
python3 subdomain_recon.py -d "vulnweb.com; ls"
PATH=/nonexistent $(which python3) subdomain_recon.py -d vulnweb.com
python3 subdomain_recon.py -d vulnweb.com -o /root/results
```

The first two reject bad input before anything runs. The third hides the tools by pointing the search path at an empty place, and the script reports that subfinder was not found. The fourth asks for a folder that a normal user may not create, and the script explains the permission problem in plain English. Every test ended with a clear message and no Python error dump.

![Four deliberate error tests and their clean messages](screenshots/10-error-handling-tests.png)

## Step 10: Add the Discord alert

For the bonus, I wanted the script to tell me when a scan finishes. I created a private Discord server, made a webhook in its settings and copied the address. A webhook is a private web address that lets a program post a message into a channel. Because anyone who holds it can post to that channel, it works like a password and must never appear in the code, in a screenshot or on GitHub.

Instead, I stored it in an environment variable, a named setting held by the terminal session. The `-s` option keeps the pasted address off the screen and out of the command history, and the `echo` line prints only its length so I can check it was saved without revealing it.

```bash
read -s DISCORD_WEBHOOK_URL
export DISCORD_WEBHOOK_URL
echo ${#DISCORD_WEBHOOK_URL}
```

Before touching the script, I sent a test message with curl. The success code `204` means Discord accepted it.

```bash
curl -s -o /dev/null -w "%{http_code}\n" -H "Content-Type: application/json" -d '{"content": "Test alert from my recon project"}' "$DISCORD_WEBHOOK_URL"
```

![The webhook test in the terminal, showing only the length and the success code](screenshots/11-webhook-test-terminal.png)

![The test message arriving in the Discord channel](screenshots/12-webhook-test-discord.png)

In the script, the alert is optional. If the variable is not set, the alert is skipped and the scan still finishes.

```python
webhook_url = os.environ.get("DISCORD_WEBHOOK_URL")

# The alert is optional. If no webhook is set, skip it quietly.
if not webhook_url:
    print("[*] No DISCORD_WEBHOOK_URL set. Skipping the Discord alert.")
    return
```

I tested the alert on its own in two situations. The first command removes the variable for that one command only. The second uses a deliberately fake address.

```bash
env -u DISCORD_WEBHOOK_URL python3 -c "import subdomain_recon as s; s.send_discord_alert('Test')"
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/0/invalid python3 -c "import subdomain_recon as s; s.send_discord_alert('Test')"
```

The first skips the alert with a message. The second reports that Discord replied with status 404 and carries on without crashing. Since the results are saved before the alert is sent, a failed alert can never lose the scan.

![The alert skipped without a webhook and failing safely with a fake one](screenshots/13-alert-skip-and-failure.png)

## Step 11: Run the finished script

Finally, I ran the whole pipeline with the webhook set. It found 519 subdomains, kept the same 3 live hosts and sent the alert.

```bash
python3 subdomain_recon.py -d vulnweb.com -o results
```

![The full run ending with the alert sent](screenshots/14-full-run-with-alert.png)

The summary message arrived in the Discord channel.

![The summary alert as it appears in Discord](screenshots/15-discord-alert.png)

## Project files

The whole project is one script, plus the files that keep the repository tidy.

| File | Purpose |
|---|---|
| `src/subdomain_recon.py` | The complete script |
| `.gitignore` | Keeps Python cache files, scan results and secret files out of the repository |

## Results

| Test | Result | Evidence |
|---|---|---|
| Help menu and missing domain | Options listed, and a clear error when `-d` is missing | Screenshot 05 |
| Manual run on vulnweb.com | 518 subdomains found, 3 of them live | Screenshots 02 and 03 |
| Second check of the live list | Same 3 hosts, and two missing names gave no reply | Screenshot 04 |
| Script finds subdomains | 519 found and saved to the results folder | Screenshot 06 |
| Repeat run before the fix | 1038 lines but only 1009 unique, so the bug was confirmed | Screenshots 07 and 08 |
| Repeat run after the fix | 518 lines and 518 unique, with 3 live | Screenshot 09 |
| Invalid domain and unsafe input | Both rejected before anything ran | Screenshot 10 |
| Missing tool | Reported that subfinder was not found and stopped | Screenshot 10 |
| Unwritable folder | Plain permission message and a clean stop | Screenshot 10 |
| Webhook test message | Success code 204 and the message arrived | Screenshots 11 and 12 |
| No webhook and a fake webhook | Alert skipped, and a 404 message without a crash | Screenshot 13 |
| Full run with the alert | 3 of 519 live, and the alert sent and received | Screenshots 14 and 15 |

The number of subdomains moved between 518 and 519 across runs, and the names themselves changed, because subfinder reads public sources that change over time. A scan result is a snapshot and should be recorded with its date.

## Security practices used

* **Permission first.** I only ran the tools against vulnweb.com, a practice site that exists for security learning. Probing a host sends requests to it, so permission matters on any other target.
* **Input validation.** The domain must match the shape of a real domain before anything runs, so text such as `vulnweb.com; ls` is rejected.
* **Commands built as lists.** Input can never be read as extra commands.
* **Secrets kept out of the code.** The webhook address lives in an environment variable and was entered without being displayed or saved in the command history.
* **Safe messages.** Error messages show only status codes and reasons. The script never prints the webhook address.
* **Failing early.** Both tools are checked before any work starts, so a missing tool gives a clear message and not a half finished scan.

Known limits, which I list on purpose. The script lists names and checks which ones respond, and it does not test for weaknesses. It checks only the web ports that httpx tries by default. Discord is the only alert channel. The Ctrl+C stop is written into the script, but I have not tested it yet.

## Run it yourself

1. Install the tools on Kali Linux with `sudo apt install -y subfinder httpx-toolkit`.
2. Copy `src/subdomain_recon.py` into a folder and open a terminal in it.
3. Run `python3 subdomain_recon.py -d vulnweb.com -o results`.
4. For alerts, create a webhook in a private Discord server, then run `read -s DISCORD_WEBHOOK_URL`, paste the address, press Enter and run `export DISCORD_WEBHOOK_URL`. Run the script again in the same terminal window.
5. Open the `results` folder. `vulnweb.com.txt` holds every subdomain found and `vulnweb.com_live.txt` holds the live ones.

## What I learned

Before this project, running two security tools and copying results between them felt like routine work. Automating it showed me how much care a script needs. I learned to run each tool by hand first so I know what the script should produce, and to check any surprising number with a second method. The doubled count was a real bug, the low live count was real too, and the unexpected unique count taught me something new about the data. Only testing told me which was which. I also learned that input must be checked before it is used, that secrets belong in the environment and not in code, and that a script has to be tested on its failure paths as well as its success path.

## Next improvements

* Compare each scan with the previous one and alert only on subdomains that are new.
* Add status codes and page titles to the live results.
* Save the results as a CSV file that opens in a spreadsheet.
* Accept a file containing many domains.
* Add Telegram or Slack as alternative alert channels.
* Run the script on a schedule.
