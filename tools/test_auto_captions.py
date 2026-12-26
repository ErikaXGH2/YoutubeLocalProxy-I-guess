#!/usr/bin/env python3
"""Check native auto-caption cue timing and alignment without Gradle."""

from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "app/src/main/java/com/viitube/proxy/CaptionsEndpoint.java").read_text()
assert '"asr".equalsIgnoreCase(track.kind)' in source
assert '"captions_v3"' in source


def extract(signature):
    start = source.index(signature)
    return source[start:source.index("\n    }", start) + len("\n    }")]


java = """
class AutoCaptionsCheck {
    static class Track {
        String languageCode = "en";
        String kind = "asr";
        String name = "";
    }
""" + "\n".join(extract(signature) for signature in (
    "    static String toTranscript(String timedtext) {",
    "    static String toTranscript(String timedtext, boolean nativeAutoCaptionStyle) {",
    "    private static boolean appendAutoCaption(",
    "    private static String autoCaptionText(",
    "    private static boolean nativeAutoCaptionVersion(",
    "    private static long attribute(",
    "    private static String seconds(",
    "    static String proxyUrl(String baseUrl, String videoId, Track track) {",
    "    static String proxyUrl(String baseUrl, String videoId, Track track, int clientMajorVersion) {",
    "    private static String encode(",
)) + """
    static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }
    public static void main(String[] args) {
        check(nativeAutoCaptionVersion("13") && nativeAutoCaptionVersion("14"),
              "native caption style applies to versions 13 and 14");
        check(!nativeAutoCaptionVersion("12") && !nativeAutoCaptionVersion("15")
              && !nativeAutoCaptionVersion(null), "other versions retain default captions");
        Track track = new Track();
        check(proxyUrl("http://localhost", "abcdefghijk", track, 13)
                .contains("native_caption_version=13"), "version 13 caption route");
        check(proxyUrl("http://localhost", "abcdefghijk", track, 14)
                .contains("native_caption_version=14"), "version 14 caption route");
        check(!proxyUrl("http://localhost", "abcdefghijk", track, 15)
                .contains("native_caption_version"), "other versions keep default route");

        String timedtext = "<timedtext format=\\"3\\"><body>"
            + "<p t=\\"1000\\" d=\\"1500\\"><s t=\\"0\\">hello</s>"
            + "<s t=\\"350\\">there</s><s t=\\"700\\">friend</s></p>"
            + "</body></timedtext>";
        String automatic = toTranscript(timedtext, true);
        check(automatic.contains("<text start=\\"1.000\\" dur=\\"1.500\\">hello there friend</text>"),
              "one complete native caption");
        check(automatic.indexOf("<text") == automatic.lastIndexOf("<text"),
              "words stay together in one caption cue");
        check(!automatic.contains("a=\\"1\\""), "no rolling-caption placeholder attribute");

        String uploaded = toTranscript("<timedtext><body><p t=\\"1000\\" d=\\"1500\\">"
            + "a full sentence</p></body></timedtext>", false);
        check(uploaded.contains("<text start=\\"1.000\\" dur=\\"1.500\\">a full sentence</text>"),
              "uploaded captions remain phrase-based");
        check(!uploaded.contains("a=\\"1\\""), "alignment change only applies to auto captions");
    }
}
"""

with tempfile.TemporaryDirectory() as directory:
    directory = Path(directory)
    test = directory / "AutoCaptionsCheck.java"
    test.write_text(java)
    subprocess.run(["javac", "-d", str(directory), str(test)], check=True)
    subprocess.run(["java", "-cp", str(directory), "AutoCaptionsCheck"], check=True)
print("Auto-caption checks passed")
