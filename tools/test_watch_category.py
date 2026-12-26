#!/usr/bin/env python3
"""Check native expanded-description category rows without Gradle."""

from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
proto_dir = root / "app/src/main/java/com/viitube/proxy/proto"
source = (root / "app/src/main/java/com/viitube/proxy/YoutubeiResponses.java").read_text()


def extract(signature):
    start = source.index(signature)
    return source[start:source.index("\n    }", start) + len("\n    }")]


java = """
import com.viitube.proxy.proto.*;
import java.util.*;
class WatchCategoryCheck {
    static final ThreadLocal<Integer> CLIENT_VERSION = new ThreadLocal<Integer>();
    static final ThreadLocal<String> CLIENT_VERSION_FULL = new ThreadLocal<String>();
    static String tr(String s) { return s; }
""" + "\n".join(extract(s) for s in (
    "    static void setClientVersion(int major, String version) {",
    "    static boolean isClient143853() {",
    "    private static byte[] rawField(",
    "    private static byte[] formattedBytes(",
    "    private static byte[] metadataRow(",
    "    private static byte[] watchMetadataRows(",
    "    private static byte[] categoryMetadataRows(",
)) + """
    static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }
    static ProtoReader field(ProtoReader r, int number) throws Exception {
        while (r.hasMore()) {
            int tag = r.readTag();
            if ((tag >>> 3) == number) return r.readMessage();
            r.skip(tag);
        }
        throw new AssertionError("missing field " + number);
    }
    public static void main(String[] args) throws Exception {
        setClientVersion(14, "14.38.53");
        check(categoryMetadataRows(null) == null, "null category");
        check(categoryMetadataRows("  ") == null, "empty category");
        java.util.List<String[]> music = Arrays.asList(
            new String[]{"Song", "Born Under A Bad Sign (Live)"},
            new String[]{"Artist", "Gary Clark Jr., Booker T. Jones, John Mayer"},
            new String[]{"Licensed to YouTube by", "WMG"});
        byte[] rows = watchMetadataRows("Music", music);
        AndroidFullNextProto.SlimVideoMetadataRenderer slim =
            new AndroidFullNextProto.SlimVideoMetadataRenderer().setMetadataRows(rows);
        byte[] encoded = slim.toByteArray();
        check(Arrays.equals(encoded,
            AndroidFullNextProto.SlimVideoMetadataRenderer.parseFrom(encoded).toByteArray()),
            "row survives parsing");
        ProtoReader top = new ProtoReader(encoded, 0, encoded.length);
        ProtoReader container = field(field(top, 10), 71271859);
        ProtoReader row = field(field(container, 1), 71300886);
        ProtoReader label = field(field(row, 1), 1);
        check(label.readTag() == 10 && label.readString().equals("Category"), "label");
        check(!label.hasMore(), "native layout supplies label weight");
        ProtoReader value = field(field(row, 2), 1);
        check(value.readTag() == 10 && value.readString().equals("Music"), "category");
        check(value.readTag() == 64 && value.readInt32() == 0xff065fd4, "blue text");
        check(!value.hasMore(), "value is not bold");
        ProtoReader header = field(field(container, 1), 71300886);
        ProtoReader headerLabel = field(field(header, 1), 1);
        check(headerLabel.readTag() == 10 && headerLabel.readString().equals("Music in this video"),
              "music section header");
        check(!header.hasMore(), "header has no value");
        ProtoReader songRow = field(field(container, 1), 71300886);
        ProtoReader songLabel = field(field(songRow, 1), 1);
        check(songLabel.readTag() == 10 && songLabel.readString().equals("Song"), "song label");
        ProtoReader songValue = field(field(songRow, 2), 1);
        check(songValue.readTag() == 10
              && songValue.readString().equals("Born Under A Bad Sign (Live)"), "song title");
        check(!songValue.hasMore(), "music value is not blue");
        check(watchMetadataRows("Music", null) != null, "category without music");
        check(watchMetadataRows("", music) != null, "music without category");
        setClientVersion(14, "14.38.52");
        check(categoryMetadataRows("Music") == null, "other versions unchanged");
        check(watchMetadataRows("Music", music) == null, "music rows are version-gated");
    }
}
"""

with tempfile.TemporaryDirectory() as directory:
    directory = Path(directory)
    test = directory / "WatchCategoryCheck.java"
    test.write_text(java)
    subprocess.run(
        ["javac", "-d", str(directory), *(str(p) for p in proto_dir.glob("*.java")), str(test)],
        check=True,
    )
    subprocess.run(["java", "-cp", str(directory), "WatchCategoryCheck"], check=True)
print("Watch category checks passed")
