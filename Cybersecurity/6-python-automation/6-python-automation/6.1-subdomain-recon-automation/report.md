<p align="center">
  <img src="../../assets/logo.png" alt="Logo" width="120">
</p>

# Subdomain Recon Automation with Python

| | |
| --- | --- |
| Module | 6, Python Automation |
| Project | 6.1, Subdomain Recon Automation |
| Environment | Kali Linux inside VirtualBox |
| Tools | subfinder 2.17.0, httpx toolkit 1.9.0, Python 3 |
| Practice target | vulnweb.com, a site that exists for security learning |
| Tested | November 2026 |

## Summary

This project is a Python script that automates the first two jobs of security reconnaissance. Given a domain, it uses subfinder to list the subdomains found in public sources, saves them to a file named after the domain, then uses httpx to check which of those names answer as live websites and saves them to a second file. It takes the domain and an output folder from the command line, prints progress as it works, checks its own input, handles errors without crashing, and can send a short summary to Discord. I tested it on vulnweb.com. I first ran both tools by hand to learn what they return, then ran the script and tried to break it with invalid domains, a missing tool and a folder it was not allowed to write to.

The main challenge was a bug I found through testing. Running the script a second time into the same folder doubled the subdomain list from 519 to 1038 lines, because subfinder adds to an existing output file instead of replacing it. A line count showed only 1009 of those lines were unique, which also revealed that subfinder's list can change noticeably from one run to the next. I fixed the bug by letting the script capture subfinder's output and write the file itself, so every run starts fresh and repeated names are removed. I also learned not to trust a single result. Only 3 of about 518 names were live, so I confirmed that with a longer wait time, retries and a second tool before accepting it. Finally, the Discord alert address works like a password, so the script reads it from an environment variable and never stores it in the code.

## What this project is about

A company's main website is only one of many web addresses it may run. Names such as `shop.example.com` or `test.example.com` are called subdomains. Security teams list them because forgotten or poorly protected ones are an easy way in for attackers, and you cannot protect what you do not know about.

Doing this by hand means running two tools, copying results between them and cleaning up the output. This project turns that routine into one command that anyone on a team can repeat in the same way every time.

## Tools used

| Tool | What it does in this project |
| --- | --- |
| subfinder | Finds subdomain names from public sources such as certificate records and search datasets. It does not attack the target. |
| httpx | Sends a small web request to each name and keeps only the ones that answer. On Kali Linux the package is called `httpx-toolkit`. |
| Python 3 | Connects the tools, cleans the results, checks input and sends the alert. |
| Discord webhook | An optional private address that lets the script post a summary into a channel. |

## How the script works

1. It reads the domain and the output folder from the command line.
2. It checks that the domain looks valid and stops with a clear message if it does not.
3. It checks that subfinder and httpx are installed.
4. It creates the output folder if needed.
5. It runs subfinder, removes blank lines and repeats, and saves `<domain>.txt`.
6. It runs httpx on that list, strips the `http://` or `https://` prefix, removes repeats, and saves `<domain>_live.txt`.
7. It prints a summary and, if a webhook is configured, sends the same summary to Discord.

## What the script includes

| Feature | How it appears in the script |
| --- | --- |
| Clear comments | Every function has a short description and key decisions are explained in plain language |
| Command line options | `-d` for the domain and `-o` for the output folder, with a built in help menu |
| Loops | Cleaning subfinder output, cleaning httpx output and listing live hosts |
| Conditionals | Tool checks, empty result checks, valid domain check and the optional alert |
| Progress messages | Each stage prints a status line starting with `[*]`, `[+]` or `[!]` |
| Error handling | Missing tools, bad input, timeouts, failed tools, unwritable folders and failed alerts all give a plain message |
| Safe command building | Commands are passed as lists, so unusual input cannot add extra commands |
| Polite stop | Pressing Ctrl+C ends the script with a short message |

The full script is in this folder: [subdomain_recon.py](subdomain_recon.py).

## How to run it

Install the two tools on Kali Linux:

```bash
sudo apt update
sudo apt install -y subfinder httpx-toolkit
```

Run the script:

```bash
python3 subdomain_recon.py -d vulnweb.com -o results
```

| Option | Meaning |
| --- | --- |
| `-d`, `--domain` | The domain to look up. Required. |
| `-o`, `--output` | The folder for the result files. Optional. The default is the current folder. |
| `-h`, `--help` | Shows the help menu. |

## Optional Discord alerts

The alert is switched on by an environment variable, which is a setting stored in your terminal session and not in the code. The webhook address works like a password, so it is never written into the script or uploaded to GitHub.

```bash
read -s DISCORD_WEBHOOK_URL
export DISCORD_WEBHOOK_URL
python3 subdomain_recon.py -d vulnweb.com -o results
```

The first command waits silently while you paste the address, so it does not appear on screen or in your command history. If the variable is not set, the script skips the alert and carries on. If Discord cannot be reached, the script prints a short warning and still finishes, because the results are saved before the alert is sent. The script also sets its own User Agent label on the request, because Discord can refuse requests that use Python's default one.

## Responsible use

Only run this against domains you own or have written permission to test. This project uses vulnweb.com, a practice site that exists for security learning. Finding subdomains from public sources is quiet, but probing hosts still sends requests to them, so permission matters.

## How I built it

I built the script in small pieces and tested each piece before moving on.

### 1. Install and verify the tools

Both tools were already current and reported their versions.

![Both tools installed and reporting their versions](screenshots/01-tools-installed.png)

### 2. Run subfinder by hand

Before writing any code, I ran each tool manually so I understood what the script would automate. Subfinder found 518 subdomains for vulnweb.com.

![Manual subfinder run with the count and first ten names](screenshots/02-subfinder-manual-run.png)

### 3. Run httpx by hand

Only 3 of the 518 names were live: rest, testasp and testaspnet.

![The three live hosts found by httpx](screenshots/03-httpx-live-hosts.png)

### 4. Check the result with a second method

A short live list could mean the tool is wrong, so I checked it. A second httpx run with a longer wait and retries found the same three hosts. Then I tested two names that subfinder had found but httpx had not marked live, testphp and www, using curl. Both returned status 000, meaning no reply from my machine at that time. That does not prove they are offline for everyone, only that they did not answer here.

![curl checks returning no reply for the two missing hosts](screenshots/04-verification-check.png)

### 5. Build the command line skeleton

I started with the argument handling, the help menu and the clean error shown when the domain is missing.

![Help menu, a normal run and the missing argument error](screenshots/05-script-skeleton.png)

### 6. Add subfinder

The script now checks that the tool exists, creates the output folder and runs subfinder.

![The script running subfinder and saving the results](screenshots/06-subfinder-integrated.png)

### 7. Add httpx and find a bug

The first full run reported 1038 subdomains, exactly double the 519 from the run before. The cause was subfinder adding to the file left by that earlier run.

![First full run showing the doubled count of 1038](screenshots/07-first-full-run.png)

To check this, I compared the total number of lines with the number of unique lines. There were 1038 lines but only 1009 unique ones. If the same names had simply been written twice, the unique count would have been about 519. It was nearly double, so the two runs had found mostly different names. That was a second finding: the subdomain list from subfinder can change noticeably between runs, even though its size stayed close to 518 or 519 each time. The live hosts stayed the same three throughout.

![Total lines compared with unique lines](screenshots/07b-duplicate-check.png)

### 8. Fix the bug

The script now captures subfinder's output and writes the file itself, starting fresh each time and removing repeats. The same folder now gives 518 lines and 518 unique lines.

![Fixed run with matching total and unique counts](screenshots/08-duplicate-bug-fixed.png)

### 9. Strengthen error handling

I tried to break the script on purpose: text with spaces, a domain with a second command attached, a missing tool and a folder I had no permission to create. Each one ended with a plain message and no Python error dump.

![Four deliberate error tests](screenshots/09-error-handling-tests.png)

### 10. Add the Discord alert

I created a private Discord server and a webhook, stored the address as an environment variable, and checked it with a test message before touching the script. The terminal capture shows only the length of the address and the success code, never the address itself.

![Webhook test in the terminal](screenshots/11-webhook-test-terminal.png)

![Test message received in Discord](screenshots/11b-webhook-test-discord.png)

I then tested the alert function on its own in two situations: no webhook configured, which skips the alert, and a deliberately fake address, which gives a clear failure message and does not crash.

![Alert skipped without a webhook and reported failure with a fake one](screenshots/12-alert-skip-and-failure.png)

### 11. Final full run

![Full run ending with the alert sent](screenshots/13-full-run-with-alert.png)

![The summary alert as it appears in Discord](screenshots/13b-discord-alert.png)

## Test results

| Test | What I did | Result |
| --- | --- | --- |
| Help menu | Ran the script with `--help` | Options listed correctly |
| Missing domain | Ran the script with no arguments | Clear error asking for the domain |
| Normal run | Ran against vulnweb.com | 3 live hosts found |
| Repeat run before the fix | Ran twice into the same folder | 1038 lines but only 1009 unique, so the bug was confirmed |
| Repeat run after the fix | Compared total lines with unique lines | 518 and 518, no repeats |
| Invalid domain | Used `not a domain` | Rejected before anything ran |
| Unsafe input | Used `vulnweb.com; ls` | Rejected before anything ran |
| Missing tool | Hid the tools by emptying the search path | Script reported subfinder not found and stopped |
| Unwritable folder | Used `/root/results` as a normal user | Plain permission message and a clean stop |
| No webhook | Removed the variable for one command | Alert skipped with a message |
| Fake webhook | Used an invalid address | Failure message with status 404, no crash |
| Full run with alert | Ran against vulnweb.com with the webhook set | Discord confirmed the alert was sent and the summary appeared in the channel |

The number of subdomains varied between 518 and 519 across runs, and the names themselves changed, because subfinder reads public sources that change over time. For that reason, a scan result is only a snapshot and should be recorded with its date.

## Challenges and how I solved them

| Challenge | What I did |
| --- | --- |
| Doubled results on repeat runs | Found the cause by comparing total and unique line counts, then made the script write its own output file |
| An unexpected unique count | Expected about 519 unique names but saw 1009, which showed the subdomain list changes between runs, so I treat each scan as a dated snapshot |
| Very few live hosts out of hundreds | Rechecked with a longer wait, retries and curl before trusting the result |
| Tool naming on Kali Linux | The ProjectDiscovery httpx is packaged as `httpx-toolkit`, so the script calls that name |
| Keeping the alert address secret | Used an environment variable and kept the address out of the code, screenshots and repository |

## What I learned

* Run each tool by hand before automating it, so you know what the script should produce.
* A surprising number deserves a check. The doubled count was a real bug, the low live count was real too, and the unexpected unique count taught me something new about the data. Only testing told me which was which.
* Validating input and building commands as lists protects a script from unsafe input.
* A secret belongs in the environment, not in the code or the repository.
* Test the failure paths, not only the success path.

## Key terms

| Term | Plain meaning |
| --- | --- |
| Subdomain | A web address that sits under a main domain, such as `shop.example.com` |
| Enumeration | Listing what exists, here the subdomains of a domain |
| Probing | Sending a small request to see whether something answers |
| Live host | A name that answers web requests |
| Command line argument | An option typed after the command, such as `-d vulnweb.com` |
| Environment variable | A named setting held by the terminal session and readable by programs |
| Webhook | A private web address that lets a program post a message into a channel |
| Regular expression | A pattern used to check that text has the right shape |
| Deduplication | Removing repeated entries so each appears once |
| Return code | The number a program gives back when it finishes, where 0 means success |

## Ideas for the next version

* Add status codes and page titles to the live results.
* Save the results as a spreadsheet friendly CSV file.
* Accept a file containing many domains.
* Add Telegram or Slack as alternative alert channels.
* Run on a schedule and alert only on subdomains that were not seen the last time.
