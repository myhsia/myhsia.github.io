function isDomain(host, domain) {
    return host == domain || dnsDomainIs(host, "." + domain);
}

function FindProxyForURL(url, host) {
    var companyProxy = "PROXY 10.11.50.186:1082; DIRECT";

    host = host.toLowerCase();
    if (host.charAt(host.length - 1) == ".") {
        host = host.substring(0, host.length - 1);
    }

    var isTargetStandard = (
        // Google
        isDomain(host, "google.com")                        ||
        isDomain(host, "googlevideo.com")                   ||
        isDomain(host, "about.google")                      ||
        isDomain(host, "blog.google")                       ||
        isDomain(host, "doodles.google")                    ||
        isDomain(host, "grow.google")                       ||
        isDomain(host, "learning.google")                   ||
        isDomain(host, "safety.google")                     ||
        isDomain(host, "accounts.blogger.com")              ||
        host == "accounts.google.gr"                        ||
        dnsDomainIs(host, ".scf.usercontent.goog")          ||
        isDomain(host, "google.com.hk")                     ||

        // YouTube
        isDomain(host, "youtube.com")                       ||
        host == "www.youtube-nocookie.com"                  ||
        host == "i.ytimg.com"                               ||

        // Wikipedia
        isDomain(host, "wikipedia.org")                     ||
        isDomain(host, "wikimedia.org")                     ||
        isDomain(host, "wikisource.org")                    ||
        isDomain(host, "wikibooks.org")                     ||
        isDomain(host, "wikiquote.org")                     ||
        isDomain(host, "wikivoyage.org")                    ||
        isDomain(host, "wiktionary.org")                    ||
        isDomain(host, "wikiversity.org")                   ||
        isDomain(host, "mediawiki.org")                     ||
        isDomain(host, "wikidata.org")                      ||
        isDomain(host, "wikifunctions.org")                 ||
        host == "phab.wmfusercontent.org"                   ||
        host == "tools-static.wmflabs.org"                  ||
        host == "w.wiki"                                    ||

        // Git
        isDomain(host, "github.com")                        ||
        host == "raw.githubusercontent.com"                 ||

        // AI
        //// Hugging Face
        isDomain(host, "huggingface.co")                    ||
        host == "cas-bridge.xethub.hf.co"                   ||
        //// Microsoft Copilot
        host == "copilot.microsoft.com"                     ||

        // Docker
        isDomain(host, "docker.com")                        ||
        isDomain(host, "docker.io")                         ||
        isDomain(host, "dockerstatic.com")                  ||

        // Academic
        //// bioRxiv
        isDomain(host, "biorxiv.org")                       ||
        //// SAGE
        host == "journals.sagepub.com"                      ||
        //// LMFDB
        host == "www.lmfdb.org"                             ||

        // Tech
        host == "xdaforums.com"                             ||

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

    if (isTargetStandard) {
        return companyProxy;
    }

    return "DIRECT";
}
