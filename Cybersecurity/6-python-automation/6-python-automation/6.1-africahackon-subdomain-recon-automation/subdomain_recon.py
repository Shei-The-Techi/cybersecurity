#!/usr/bin/env python3
"""
Subdomain Recon Automation Script

Finds subdomains of a domain with subfinder, then checks which of them
are live websites with httpx. Both lists are saved to text files.
If the DISCORD_WEBHOOK_URL environment variable is set, a short summary
is also sent to a Discord channel.

Use only on domains you own or have written permission to test.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

# A valid domain is labels separated by dots, such as vulnweb.com.
# Each label uses letters, numbers or hyphens and cannot start or end with a hyphen.
DOMAIN_PATTERN = re.compile(r"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")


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


def is_valid_domain(domain):
    """Return True only if the text looks like a real domain name."""
    return len(domain) <= 253 and bool(DOMAIN_PATTERN.match(domain))


def check_tool(tool_name):
    """Make sure a required tool is installed before we try to use it."""
    if shutil.which(tool_name) is None:
        print(f"[!] Error: '{tool_name}' was not found. Install it, then run the script again.")
        sys.exit(1)
    print(f"[+] Found tool: {tool_name}")


def write_lines(path, lines):
    """Write a list of text lines to a file, replacing any older file."""
    try:
        with open(path, "w") as file:
            for line in lines:
                file.write(line + "\n")
    except OSError as error:
        print(f"[!] Error: could not write to {path}. Reason: {error}")
        sys.exit(1)


def run_subfinder(domain, output_file):
    """Run subfinder, clean its results, and save them to output_file."""
    print(f"[*] Step 1: Looking for subdomains of {domain} with subfinder...")

    # We do not use subfinder's own -o option. It adds to an old file instead of
    # replacing it, which doubled our results. We capture the output and save
    # the file ourselves, so every run starts fresh.
    # The command is a list, not one text string, so odd input cannot add extra commands.
    command = ["subfinder", "-d", domain, "-silent"]

    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        print("[!] Error: subfinder took too long and was stopped.")
        sys.exit(1)

    # A return code of 0 means the tool finished without problems.
    if result.returncode != 0:
        print("[!] Error: subfinder failed.")
        print(result.stderr.strip())
        sys.exit(1)

    # Clean the output: skip blank lines and names we have already seen.
    subdomains = []
    for line in result.stdout.splitlines():
        name = line.strip().lower()
        if name and name not in subdomains:
            subdomains.append(name)

    if not subdomains:
        print("[!] subfinder found no subdomains.")
        return []

    # Save the clean list, replacing any older file.
    subdomains.sort()
    write_lines(output_file, subdomains)

    print(f"[+] subfinder found {len(subdomains)} unique subdomains. Saved to {output_file}")
    return subdomains


def run_httpx(subdomain_file):
    """Check which subdomains answer as live websites using httpx."""
    print("[*] Step 2: Checking which subdomains are live with httpx...")
    print("[*] This can take a minute or two. Please wait.")

    command = [
        "httpx-toolkit",
        "-l", subdomain_file,
        "-silent",
        "-nc",
        "-timeout", "15",
        "-retries", "2",
    ]

    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        print("[!] Error: httpx took too long and was stopped.")
        sys.exit(1)

    if result.returncode != 0:
        print("[!] Error: httpx failed.")
        print(result.stderr.strip())
        sys.exit(1)

    # httpx returns full addresses such as http://rest.vulnweb.com.
    # This loop turns them into clean host names and removes duplicates.
    live_hosts = []
    for line in result.stdout.splitlines():
        url = line.strip()
        if not url:
            continue
        host = url.split("://", 1)[-1].split("/")[0]
        if host not in live_hosts:
            live_hosts.append(host)

    return sorted(live_hosts)


def build_alert_message(domain, total, live_hosts):
    """Create a short summary of the scan for the alert."""
    lines = [
        f"Recon finished for {domain}",
        f"Subdomains found: {total}",
        f"Live hosts: {len(live_hosts)}",
    ]

    # Show at most 20 hosts so the message stays short.
    for host in live_hosts[:20]:
        lines.append(host)
    if len(live_hosts) > 20:
        lines.append(f"and {len(live_hosts) - 20} more")

    # Discord allows at most 2000 characters in one message.
    return "\n".join(lines)[:1900]


def send_discord_alert(message):
    """Send a short message to Discord.

    The webhook address is read from an environment variable, so the secret
    is never stored in this file or pushed to GitHub.
    """
    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL")

    # The alert is optional. If no webhook is set, skip it quietly.
    if not webhook_url:
        print("[*] No DISCORD_WEBHOOK_URL set. Skipping the Discord alert.")
        return

    data = json.dumps({"content": message}).encode("utf-8")
    request = urllib.request.Request(
        webhook_url,
        data=data,
        headers={
            "Content-Type": "application/json",
            # Discord rejects Python's default User-Agent, so we set our own.
            "User-Agent": "SubdomainReconScript/1.0",
        },
        method="POST",
    )

    # A failed alert must never crash the script, and we never print the URL.
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            if response.status == 204:
                print("[+] Discord alert sent.")
            else:
                print(f"[!] Discord answered with an unexpected status: {response.status}")
    except urllib.error.HTTPError as error:
        print(f"[!] Discord alert failed. The server replied with status {error.code}.")
    except urllib.error.URLError as error:
        print(f"[!] Discord alert failed. Could not reach Discord: {error.reason}")


def main():
    """Main entry point of the script."""
    args = parse_arguments()
    domain = args.domain.strip().lower()

    # Check the input before running anything.
    if not is_valid_domain(domain):
        print(f"[!] Error: '{args.domain}' is not a valid domain. Example: vulnweb.com")
        sys.exit(1)

    print(f"[*] Target domain: {domain}")
    print(f"[*] Output folder: {args.output}")

    # Check both tools first, so we fail early with a clear message.
    check_tool("subfinder")
    check_tool("httpx-toolkit")

    # Create the output folder if it does not exist yet.
    try:
        os.makedirs(args.output, exist_ok=True)
    except OSError as error:
        print(f"[!] Error: could not create the folder '{args.output}'. Reason: {error}")
        sys.exit(1)

    subdomain_file = os.path.join(args.output, f"{domain}.txt")
    live_file = os.path.join(args.output, f"{domain}_live.txt")

    subdomains = run_subfinder(domain, subdomain_file)

    if not subdomains:
        print("[!] Nothing to check. Stopping here.")
        return

    live_hosts = run_httpx(subdomain_file)
    write_lines(live_file, live_hosts)

    if live_hosts:
        print(f"[+] {len(live_hosts)} of {len(subdomains)} subdomains are live. Saved to {live_file}")
        print("[*] Live hosts:")
        for host in live_hosts:
            print(f"    {host}")
    else:
        print("[!] No live hosts were found.")

    # Send the summary to Discord if a webhook is configured.
    send_discord_alert(build_alert_message(domain, len(subdomains), live_hosts))

    print("[*] Done.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        # Raised when the user presses Ctrl+C.
        print("\n[!] Stopped by the user. Exiting.")
        sys.exit(130)
