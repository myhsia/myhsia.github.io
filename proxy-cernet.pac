function isDomain(host, domain) {
    return host == domain || dnsDomainIs(host, "." + domain);
}

function FindProxyForURL(url, host) {
    var companyProxy = "PROXY 10.11.50.186:1082; DIRECT";

    host = host.toLowerCase();
    if (host.charAt(host.length - 1) == ".") {
        host = host.substring(0, host.length - 1);
    }

    // macOS resolves the Scholar suffixes through the per-domain DoH resolver,
    // so only the AUX group needs the university proxy.
    // Scholar entries that would otherwise match an AUX wildcard.
    var isTargetScholarException = (
        isDomain(host, "google.com.hk")
    );

    var isTargetAUX = (
        // Google
        shExpMatch(host, "accounts.google.com.*")           ||
        //// AI Mode / Search Labs
        host == "www.google.com"                            ||
        isDomain(host, "labs.google.com")                   ||
        isDomain(host, "labs.google")                       ||

        // AI
        isDomain(host, "deepseek.com")                      ||

        // Wikipedia
        isDomain(host, "wikinews.org")                      ||
        host == "tools.wmflabs.org"                         ||
        host == "xtools.wmflabs.org"                        ||

        // Git
        isDomain(host, "windows.net")                       ||

        // AI
        //// Perplexity
        host == "www.perplexity.ai"                         ||
        //// Others
        host == "3dserver.hitem3d.ai"                       ||

        // Academic
        //// arXiv
        isDomain(host, "arxiv.org")                         ||
        //// NCBI
        host == "ftp.wip.ncbi.nlm.nih.gov"                  ||
        host == "www.ncbi.nlm.nih.gov"                      ||
        //// DARPA
        host == "www.darpa.mil"                             ||

        // Tech
        isDomain(host, "linux.do")                          ||
        isDomain(host, "v2ex.com")                          ||

        // CDN & Others
        //// IHS
        isDomain(host, "cloudflareinsights.com")            ||
        isDomain(host, "gravatar.com")                      ||
        isDomain(host, "imgur.com")                         ||
        isDomain(host, "stripe.network")                    ||
        //// Python
        isDomain(host, "analytics.python.org")              ||
        isDomain(host, "ethicalads.io")                     ||
        //// ScienceDirect
        isDomain(host, "pendo.io")                          ||
        isDomain(host, "elsevier.com")                      ||
        isDomain(host, "newrelic.com")                      ||
        //// Others
        host == "blala.ink"                                 ||
        host == "url.fengxinzi.work"
    );

    if (isTargetScholarException) {
        return "DIRECT";
    }

    if (isTargetAUX) {
        return companyProxy;
    }

    return "DIRECT";
}
