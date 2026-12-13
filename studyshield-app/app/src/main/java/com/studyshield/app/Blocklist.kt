package com.studyshield.app

import java.net.URLDecoder

/** Decides whether an address typed or shown in a browser should be blocked. */
object Blocklist {
    private val adultDomains = setOf(
        "pornhub.com", "xvideos.com", "xnxx.com", "xhamster.com", "redtube.com", "youporn.com", "tube8.com",
        "spankbang.com", "eporner.com", "beeg.com", "tnaflix.com", "motherless.com", "erome.com", "fapello.com",
        "txxx.com", "hqporner.com", "daftsex.com", "sxyprn.com", "noodlemagazine.com", "drtuber.com",
        "thumbzilla.com", "fuq.com", "porntrex.com", "xozilla.com", "4tube.com", "nuvid.com", "upornia.com",
        "hclips.com", "vjav.com", "missav.com", "missav.ws", "jable.tv", "supjav.com", "javhd.com", "cam4.com",
        "bongacams.com", "myfreecams.com", "camsoda.com", "stripchat.com", "chaturbate.com", "livejasmin.com",
        "onlyfans.com", "fansly.com", "manyvids.com", "clips4sale.com", "brazzers.com", "realitykings.com",
        "bangbros.com", "naughtyamerica.com", "nhentai.net", "e-hentai.org", "exhentai.org", "rule34.xxx",
        "gelbooru.com", "e621.net", "iwara.tv", "luxuretv.com", "sex.com", "pornpics.com", "imagefap.com",
        "youjizz.com", "slutload.com", "empflix.com", "3movs.com", "anysex.com", "hotmovs.com", "pornone.com",
        "f95zone.to", "thothub.to", "influencersgonewild.com", "desi49.com", "antarvasna.com", "indianpornvideos.com",
        "kamababa.desi", "fsiblog.com", "masahub.net", "mydesi.net", "aagmaal.com"
    )

    // Words inside a website name that mean "adult site".
    private val adultHostWords = Regex(
        "(porn|xxx|xvideo|xnxx|xhamster|hentai|redtube|youporn|nsfw|brazzers|chaturbate|stripchat|onlyfans|livejasmin|spankbang|rule34|camgirl|antarvasna)"
    )

    // Words in a search that mean "looking for adult content". ("sex ratio" etc. is NOT blocked: it's exam material.)
    private val adultSearch = Regex(
        "(porn|xxx|nude|naked|nsfw|hentai|xvideo|xnxx|xhamster|onlyfans|boobs|blowjob|milf|" +
            "sexy?\\s*(video|clip|movie|scene|photo|pic|chat)|desi\\s*mms|antarvasna)",
        RegexOption.IGNORE_CASE
    )

    /** Returns "adult", "search", "shorts", "reels" or null (allowed). */
    fun check(raw: String?, shortsOn: Boolean, reelsOn: Boolean): String? {
        if (raw.isNullOrBlank()) return null
        val text = raw.trim().lowercase()
        val noScheme = text.substringAfter("://")
        val host = noScheme.substringBefore('/').substringBefore('?').substringBefore(':')
        val looksLikeAddress = host.contains('.') && !host.contains(' ')

        if (looksLikeAddress) {
            val bare = host.removePrefix("www.").removePrefix("m.")
            if (adultDomains.any { bare == it || bare.endsWith(".$it") }) return "adult"
            if (adultHostWords.containsMatchIn(host)) return "adult"
            if (shortsOn && (bare.endsWith("youtube.com") || bare == "youtu.be") && noScheme.contains("/shorts")) return "shorts"
            if (reelsOn && bare.endsWith("instagram.com") && Regex("/reels?(/|$|\\?)").containsMatchIn(noScheme)) return "reels"
            val query = noScheme.substringAfter('?', "")
            if (query.isNotEmpty() && adultSearch.containsMatchIn(decode(query))) return "search"
        } else {
            // Something you are typing into the address bar as a search
            if (adultSearch.containsMatchIn(text)) return "search"
        }
        return null
    }

    private fun decode(s: String): String =
        try { URLDecoder.decode(s, "UTF-8") } catch (e: Exception) { s }
}
