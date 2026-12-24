#!/usr/bin/env python3
# %%
"""Build the full (iOS) and reduced (macOS) PAC files from pac-rules.json."""

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, "pac-rules.json")
FULL_PAC = os.path.join(HERE, "proxy.pac")
CERNET_PAC = os.path.join(HERE, "proxy-cernet.pac")
RESOLVER_DIR = os.path.expanduser("~/.config/opencode/scholar-doh/resolver")

HEAD = """function isDomain(host, domain) {
    return host == domain || dnsDomainIs(host, "." + domain);
}

function FindProxyForURL(url, host) {
    var companyProxy = "%s";

    host = host.toLowerCase();
    if (host.charAt(host.length - 1) == ".") {
        host = host.substring(0, host.length - 1);
    }

"""

def suffixes(items):
    names = []
    for item in items:
        if item.startswith("//"):
            continue
        match = re.fullmatch(r'isDomain\(host, "([^"]+)"\)', item)
        if match:
            names.append(match.group(1))
            continue
        match = re.fullmatch(r'host == "([^"]+)"', item)
        if match:
            names.append(match.group(1))
            continue
        match = re.fullmatch(r'dnsDomainIs\(host, "\.([^"]+)"\)', item)
        if match:
            names.append(match.group(1))
            continue
        raise SystemExit("unrecognised Scholar entry: " + item)
    return sorted(names)


def render_items(items):
    exprs = [item for item in items if not item.startswith("//")]
    last_expr = exprs[-1] if exprs else None
    lines = []
    for item in items:
        if item.startswith("//"):
            if item.startswith("// ") and not item.startswith("////") and lines and lines[-1] != "":
                lines.append("")
            lines.append("        " + item)
            continue
        suffix = "" if item == last_expr else "||"
        if suffix:
            lines.append("        " + item.ljust(52) + suffix)
        else:
            lines.append("        " + item)
    return "\n".join(lines)


def expr_pattern(item):
    match = re.fullmatch(r'isDomain\(host, "([^"]+)"\)', item)
    if match:
        return "isDomain", match.group(1)
    match = re.fullmatch(r'host == "([^"]+)"', item)
    if match:
        return "host", match.group(1)
    match = re.fullmatch(r'dnsDomainIs\(host, "\.([^"]+)"\)', item)
    if match:
        return "dnsDomainIs", match.group(1)
    match = re.fullmatch(r'shExpMatch\(host, "([^"]+)"\)', item)
    if match:
        return "shExpMatch", match.group(1)
    raise SystemExit("unrecognised PAC entry: " + item)


def expr_sample(item):
    kind, value = expr_pattern(item)
    if kind in ("isDomain", "host"):
        return value
    if kind == "dnsDomainIs":
        return "x." + value
    return value.replace("*", "example")


def expr_matches(item, host):
    kind, value = expr_pattern(item)
    if kind == "isDomain":
        return host == value or host.endswith("." + value)
    if kind == "host":
        return host == value
    if kind == "dnsDomainIs":
        return host.endswith("." + value)
    pattern = re.escape(value).replace("\\*", ".*")
    return re.fullmatch(pattern, host) is not None


def scholar_exceptions(data):
    aux_exprs = [item for item in data["aux"] if not item.startswith("//")]
    exceptions = []
    for item in data["scholar"]:
        if item.startswith("//"):
            continue
        hosts = [expr_sample(item)]
        match = re.fullmatch(r'isDomain\(host, "([^"]+)"\)', item)
        if match:
            hosts.append("accounts." + match.group(1))
        if any(expr_matches(aux_item, host) for host in hosts for aux_item in aux_exprs):
            exceptions.append(item)
    return exceptions


def build_full(data):
    combined = data["scholar"] + data["aux"]
    body = ("    var isTargetStandard = (\n" + render_items(combined) + "\n    );\n\n"
            "    if (isTargetStandard) {\n        return companyProxy;\n    }\n\n    return \"DIRECT\";\n}\n")
    return HEAD % data["proxy"] + body


def build_macos(data):
    prose = ("    // macOS resolves the Scholar suffixes through the per-domain DoH resolver,\n"
             "    // so only the AUX group needs the university proxy.\n")
    exceptions = scholar_exceptions(data)
    guard = ""
    if exceptions:
        guard = ("    // Scholar entries that would otherwise match an AUX wildcard.\n"
                 "    var isTargetScholarException = (\n" + render_items(exceptions) +
                 "\n    );\n\n")
    body = guard + "    var isTargetAUX = (\n" + render_items(data["aux"]) + "\n    );\n"
    tail = "\n"
    if exceptions:
        tail += "    if (isTargetScholarException) {\n        return \"DIRECT\";\n    }\n\n"
    tail += "    if (isTargetAUX) {\n        return companyProxy;\n    }\n\n    return \"DIRECT\";\n}\n"
    return HEAD % data["proxy"] + prose + body + tail


def exprs(items):
    return [item for item in items if not item.startswith("//")]


def block_exprs(text, var):
    match = re.search(r'    var ' + re.escape(var) + r' = \((.*?)\n    \);', text, re.S)
    if not match:
        return []
    out = []
    for line in match.group(1).splitlines():
        item = line.strip()
        if not item or item.startswith("//"):
            continue
        out.append(re.sub(r'\s*\|\|\s*$', '', item).strip())
    return out


def validate_relation(data, full_text, mac_text):
    doh = exprs(data["scholar"])
    aux = exprs(data["aux"])
    exceptions = exprs(scholar_exceptions(data))
    full = block_exprs(full_text, "isTargetStandard")
    mac_aux = block_exprs(mac_text, "isTargetAUX")
    mac_exc = block_exprs(mac_text, "isTargetScholarException")
    errors = []
    if len(full) != len(set(full)) or set(full) != set(doh) | set(aux):
        errors.append("proxy.pac != doh union aux")
    if not set(doh) <= set(full):
        errors.append("doh not subset of proxy.pac")
    if not set(aux) <= set(full):
        errors.append("aux not subset of proxy.pac")
    if mac_aux != aux:
        errors.append("proxy-cernet aux != aux")
    if mac_exc != exceptions or not set(mac_exc) <= set(doh):
        errors.append("proxy-cernet exceptions not subset of doh")
    if errors:
        raise SystemExit("PAC relation check failed: " + "; ".join(errors))
    print("relation: doh(%d) + proxy-cernet.pac proxy(%d) = proxy.pac(%d); subsets OK" % (
        len(doh), len(mac_aux), len(full)))


def main():
    data = json.load(open(RULES))
    names = suffixes(data["scholar"])
    if os.path.isdir(RESOLVER_DIR):
        installed = sorted(os.listdir(RESOLVER_DIR))
        if installed != names:
            missing = sorted(set(names) - set(installed))
            extra = sorted(set(installed) - set(names))
            raise SystemExit("resolver mismatch: missing=%s extra=%s" % (missing, extra))
    full_text = build_full(data)
    mac_text = build_macos(data)
    validate_relation(data, full_text, mac_text)
    open(FULL_PAC, "w").write(full_text)
    open(CERNET_PAC, "w").write(mac_text)
    print("wrote proxy.pac (full: Scholar %d, AUX %d) and proxy-cernet.pac (reduced: AUX %d); %d Scholar suffixes match resolver/" % (
        sum(1 for i in data["scholar"] if not i.startswith("//")),
        sum(1 for i in data["aux"] if not i.startswith("//")),
        sum(1 for i in data["aux"] if not i.startswith("//")),
        len(names)))


if __name__ == "__main__":
    main()
