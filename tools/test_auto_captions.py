#!/usr/bin/env python3
"""Check native auto-caption cue timing and alignment without Gradle."""

from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "app/src/main/java/com/viitube/proxy/CaptionsEndpoint.java").read_text()
assert '"asr".equalsIgnoreCase(track.kind)' in source
assert '"captions_v2"' in source


def extract(signature):
    start = source.index(signature)
    return source[start:source.index("\n    }", start) + len("\n    }")]


java = """
class AutoCaptionsCheck {
""" + "\n".join(extract(signature) for signature in (
    "    static String toTranscript(String timedtext) {",
    "    static String toTranscript(String timedtext, boolean wordByWord) {",
    "    private static boolean appendWordCaptions(",
    "    private static long attribute(",
    "    private static String seconds(",
)) + """
    static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }
    public static void main(String[] args) {
        String timedtext = "<timedtext format=\\"3\\"><body>"
            + "<p t=\\"1000\\" d=\\"1500\\"><s t=\\"0\\">hello</s>"
            + "<s t=\\"350\\">there</s><s t=\\"700\\">friend</s></p>"
            + "</body></timedtext>";
        String automatic = toTranscript(timedtext, true);
        check(automatic.contains("<text start=\\"1.000\\" dur=\\"0.350\\" a=\\"1\\">hello</text>"),
              "first word timing and left alignment");
        check(automatic.contains("<text start=\\"1.350\\" dur=\\"0.350\\" a=\\"1\\">there</text>"),
              "second word timing");
        check(automatic.contains("<text start=\\"1.700\\" dur=\\"0.800\\" a=\\"1\\">friend</text>"),
              "last word timing");
        check(automatic.indexOf("</text><text") >= 0, "separate native word cues");

        String multiword = toTranscript("<timedtext><body><p t=\\"0\\" d=\\"1000\\">"
            + "<s t=\\"0\\">one two</s></p></body></timedtext>", true);
        check(multiword.contains("<text start=\\"0.000\\" dur=\\"0.500\\" a=\\"1\\">one</text>"),
              "split multiword speech segment");
        check(multiword.contains("<text start=\\"0.500\\" dur=\\"0.500\\" a=\\"1\\">two</text>"),
              "distribute segment timing");

        String inferred = toTranscript("<timedtext><body><p t=\\"0\\" d=\\"900\\">"
            + "<s>one</s><s>two</s><s>three</s></p></body></timedtext>", true);
        check(inferred.contains("<text start=\\"0.000\\" dur=\\"0.300\\" a=\\"1\\">one</text>"),
              "infer missing word timings");
        check(inferred.contains("<text start=\\"0.600\\" dur=\\"0.300\\" a=\\"1\\">three</text>"),
              "infer final word timing");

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
