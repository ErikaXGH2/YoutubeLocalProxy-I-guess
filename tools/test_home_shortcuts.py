#!/usr/bin/env python3
"""Check the 2019 Home chips, shortcuts, and native navigation without Gradle."""

from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
proto_dir = root / "app/src/main/java/com/viitube/proxy/proto"
source = (root / "app/src/main/java/com/viitube/proxy/YoutubeiResponses.java").read_text()
endpoint = (root / "app/src/main/java/com/viitube/proxy/YoutubeiEndpoint.java").read_text()
innertube = (root / "app/src/main/java/com/viitube/proxy/InnertubeEndpoint.java").read_text()


def extract(signature, start=0):
    start = source.index(signature, start)
    return source[start:source.index("\n    }", start) + len("\n    }")]

def extract_endpoint(signature):
    start = endpoint.index(signature)
    return endpoint[start:endpoint.index("\n    }", start) + len("\n    }")]

def extract_innertube(signature):
    start = innertube.index(signature)
    return innertube[start:innertube.index("\n    }", start) + len("\n    }")]


tab = "    private static VideoListProto.Root.ResponseBody.SingleColumnBrowseResultsRenderer.Tabs tab("
second_tab = source.index(tab, source.index(tab) + 1)
route_start = endpoint.index('        if ("FEwhat_to_watch".equals(id) && YoutubeiResponses.isClient143853()')
route = endpoint[route_start:endpoint.index(
    "\n        YoutubeiResponses.HomeExtras homeTopics", route_start)]
java = """
import com.viitube.proxy.proto.*;
import org.json.*;
import java.util.*;
class HomeShortcutsCheck {
    static final int PIVOT_BAR_VERSION = 12;
    static final String HOME_TOPIC_PARAMS = "vtphome:";
    static final String[] TRENDING_CATEGORIES = {"Music", "Gaming", "News", "Movies"};
    static final ThreadLocal<Boolean> FRESH_BROWSE = new ThreadLocal<>();
    static boolean client2019;
    static boolean isClient143853() { return client2019; }
    static String tr(String s) { return s; }
    static class InnertubeEndpoint {
        static String searched = "";
        static String browsedParams = "";
        static int searchCount = 0;
        static boolean fail = false;
        static boolean empty = false;
        static List<HomeTopic> availableTopics = new ArrayList<HomeTopic>(Arrays.asList(
                new HomeTopic("Baking", ""), new HomeTopic("DIY Projects", ""),
                new HomeTopic("Recently Uploaded", ""), new HomeTopic("Music", ""),
                new HomeTopic("Gaming", ""), new HomeTopic("News", ""), new HomeTopic("Movies", "")));
        static class HomeTopic {
            String title;
            String params;
            HomeTopic(String title, String params) { this.title = title; this.params = params; }
        }
        static List<HomeTopic> homeTopics(Config config) {
            return homeTopics(config, false);
        }
        static List<HomeTopic> homeTopics(Config config, boolean forceRefresh) {
            return availableTopics.isEmpty() ? defaultHomeTopics()
                    : new ArrayList<HomeTopic>(availableTopics);
        }
""" + extract_innertube("    private static List<HomeTopic> defaultHomeTopics()") + """
        static class SearchPage { List<Video> videos = new ArrayList<>(); }
        static List<Video> homeTopicFeed(String params, int count, Config config) {
            if (fail) throw new RuntimeException("browse unavailable");
            browsedParams = params;
            return Arrays.asList(new Video("browse-filtered"));
        }
        static List<Video> recentlyUploaded(int count, Config config) throws Exception {
            if (fail) throw new Exception("search unavailable");
            searched = "recent";
            return Arrays.asList(new Video("recent"));
        }
        static SearchPage searchPage(String query, int start, int count, Config config, Context context,
                                     boolean forceRefresh)
                throws Exception {
            if (fail) throw new Exception("search unavailable");
            searchCount++;
            searched = query;
            SearchPage page = new SearchPage();
            if (!empty) page.videos.add(new Video("filtered"));
            return page;
        }
        static class Video {
            String id;
            Video(String id) { this.id = id; }
        }
    }
    static class HomeExtras {
        List<String> topics = new ArrayList<>();
        Map<String, String> topicParams = new HashMap<>();
        String selectedTopic = "";
        boolean showHomeShortcuts = true;
        List<ChannelEndpoint.Post> posts = new ArrayList<>();
        List<InnertubeEndpoint.Video> subscriptionVideos = new ArrayList<>();
        List<String[]> channels = new ArrayList<>();
        String continuation;
    }
    static class ChannelEndpoint { static class Post {} }
    static class HomePosts {
        List<ChannelEndpoint.Post> items = Collections.emptyList();
        boolean complete = true;
    }
    static HomePosts homePosts(List<InnertubeEndpoint.Video> videos, Config config) {
        return new HomePosts();
    }
    static VideoListProto.CommunityPostThreadRenderer communityPost(ChannelEndpoint.Post post) {
        return new VideoListProto.CommunityPostThreadRenderer();
    }
    static class YoutubeiResponses {
        static final String HOME_TOPIC_PARAMS = HomeShortcutsCheck.HOME_TOPIC_PARAMS;
        static class HomeExtras extends HomeShortcutsCheck.HomeExtras {}
        static boolean isClient143853() { return client2019; }
        static byte[] home(int version, List<InnertubeEndpoint.Video> videos, List<InnertubeEndpoint.Video> second,
                long now, Map<String, String> avatars, boolean signedIn, HomeExtras extras) {
            return HomeShortcutsCheck.home(version, videos, second, now, avatars, signedIn, extras);
        }
        static byte[] homeWithInboxBadge(byte[] response, int version, boolean signedIn) { return response; }
    }
    static class YouTubeAuth {
        static boolean signedIn() { return false; }
        static String accountName() { return ""; }
    }
    static class Config {
        static boolean shortcuts = true;
        boolean getBool(String key, boolean fallback) {
            check(key.equals("home_music_originals") && fallback, "shortcut setting and default");
            return shortcuts;
        }
    }
    static class Context {}
    static class Request {
        String params;
        Request(String params) { this.params = params; }
        String getParams() { return params; }
    }
    static class TasteProfile {
        static TasteProfile get(Context context) { return new TasteProfile(); }
        List<String> searches(int count) { return Arrays.asList("Space"); }
    }
    static final long PROFILE_MAX_AGE_MS = 30000;
    static final Map<String, byte[]> cache = new HashMap<>();
    static byte[] cached(Context context, String key, long age) { return cache.get(key); }
    static void store(Context context, String key, byte[] answer) { cache.put(key, answer); }
    static String feedCardCacheSuffix() { return ""; }
    static Map<String, String> feedAvatars(List<InnertubeEndpoint.Video> videos, Config config) {
        return Collections.emptyMap();
    }
    static byte[] protobuf(byte[] answer) { return answer; }
    static VideoListProto.Root.ResponseBody.SingleColumnBrowseResultsRenderer.Tabs homeShelves(
            List<InnertubeEndpoint.Video> videos, long now, Map<String, String> avatars,
            int icon, boolean signedIn, HomeExtras extras) {
        return tab("FEwhat_to_watch", "Home", true, icon, videoSections(videos, now));
    }
    static VideoListProto.Root.ResponseBody.SingleColumnBrowseResultsRenderer.Tabs accountTab(
            boolean signedIn, HomeExtras extras) {
        return tab("FEaccount", "Account", false, 0, tabContent());
    }
    static ProtoMessage channelBar(List<String[]> channels) { return null; }
    static VideoListProto.Root.ResponseBody.SingleColumnBrowseResultsRenderer.Tabs.TabRenderer
            .ContentEntry.ContentData.ContentActualData videoSections(
                    List<InnertubeEndpoint.Video> videos, long now) {
        return videoSections(videos, now, false, Collections.emptyMap());
    }
    static VideoListProto.Root.ResponseBody.SingleColumnBrowseResultsRenderer.Tabs.TabRenderer
            .ContentEntry.ContentData.ContentActualData videoSections(
                    List<InnertubeEndpoint.Video> videos, long now, boolean cards, Map<String, String> avatars) {
        var content = tabContent();
        for (InnertubeEndpoint.Video video : videos) {
            content.addSection(new VideoListProto.ItemSectionRenderer().addIcsContent(
                new VideoListProto.ItemSectionRenderer.IcsContents().addVideo(
                    new VideoListProto.CompactVideoRenderer().setVideoId(video.id))));
        }
        return content;
    }
""" + "\n".join((
    extract("    private static VideoListProto.TextRuns browseRuns(String text)"),
    extract("    private static VideoListProto.BrowseNavigation browseNavigation("),
    extract("    private static byte[] rawField("),
    extract("    private static byte[] iconBytes("),
    extract("    private static VideoListProto.Root browseRoot()"),
    extract(tab),
    extract(tab, second_tab),
    extract("    private static VideoListProto.Root.ResponseBody.SingleColumnBrowseResultsRenderer.Tabs.TabRenderer.ContentEntry.ContentData sectionList("),
    extract("    private static VideoListProto.Root.ResponseBody.SingleColumnBrowseResultsRenderer.Tabs.TabRenderer\n            .ContentEntry.ContentData.ContentActualData tabContent()"),
    extract("    private static byte[] finishBrowse("),
    extract("    private static VideoListProto.Root.HeaderRender textHeader("),
    extract("    private static VideoListProto.AccountTabLink browseLink("),
    extract("    static byte[] home(int clientMajorVersion,"),
    extract("    private static VideoListProto.Root.ResponseBody.SingleColumnBrowseResultsRenderer.Tabs.TabRenderer\n            .ContentEntry.ContentData.ContentActualData homeVideoSections("),
    extract("    private static VideoListProto.Root.ResponseBody.SingleColumnBrowseResultsRenderer.Tabs.TabRenderer\n            .ContentEntry.ContentData.ContentActualData homeTopics("),
    extract("    private static byte[] homeTopicChip("),
    extract("    private static VideoListProto.Root.ResponseBody.SingleColumnBrowseResultsRenderer.Tabs.TabRenderer\n            .ContentEntry.ContentData.ContentActualData homeShortcuts()"),
    extract("    private static byte[] homeShortcutButton("),
    extract_endpoint("    private static YoutubeiResponses.HomeExtras homeTopicExtras("),
    extract_endpoint("    static boolean forceFreshBrowse()"),
)) + """
    static byte[] routedTopic(String id, Request request) throws Exception {
        int version = 14;
        String gl = "US";
        long now = 0;
        Config config = new Config();
        Context context = new Context();
""" + route + """
        return null;
    }
    static void check(boolean value, String message) { if (!value) throw new AssertionError(message); }
    static byte[] field(byte[] bytes, int number) throws Exception {
        return field(bytes, number, 0);
    }
    static byte[] field(byte[] bytes, int number, int occurrence) throws Exception {
        ProtoReader reader = new ProtoReader(bytes, 0, bytes.length);
        while (reader.hasMore()) {
            int tag = reader.readTag();
            if ((tag >>> 3) == number && occurrence-- == 0) return reader.readBytes();
            reader.skip(tag);
        }
        return null;
    }
    static int integer(byte[] bytes, int number) throws Exception {
        ProtoReader reader = new ProtoReader(bytes, 0, bytes.length);
        while (reader.hasMore()) {
            int tag = reader.readTag();
            if ((tag >>> 3) == number) return reader.readInt32();
            reader.skip(tag);
        }
        return 0;
    }
    static String stringField(byte[] bytes, int number) throws Exception {
        ProtoReader reader = new ProtoReader(bytes, 0, bytes.length);
        while (reader.hasMore()) {
            int tag = reader.readTag();
            if ((tag >>> 3) == number) return reader.readString();
            reader.skip(tag);
        }
        return null;
    }
    static void fallback(byte[] deepLink, int fieldNumber) throws Exception {
        VideoListProto.BrowseNavigation nav = VideoListProto.BrowseNavigation.parseFrom(
                field(deepLink, fieldNumber));
        check(nav.hasUrl() && nav.getUrl().getUrl().equals("https://music.youtube.com/"), "browser fallback");
    }
    public static void main(String[] args) throws Exception {
        check(!forceFreshBrowse(), "fresh browse state defaults off");
        FRESH_BROWSE.set(Boolean.TRUE);
        check(forceFreshBrowse(), "fresh browse state is request-local");
        FRESH_BROWSE.remove();
        check(!forceFreshBrowse(), "fresh browse state clears after the request");
        List<InnertubeEndpoint.Video> videos = Arrays.asList(
                new InnertubeEndpoint.Video("one"), new InnertubeEndpoint.Video("two"));
        for (boolean signedIn : new boolean[]{true, false}) {
            for (int version : new int[]{13, 14, 15}) {
                client2019 = version == 14;
                HomeExtras extras = homeTopicExtras("", new Config());
                byte[] result = home(version, videos, videos, 0, Collections.emptyMap(), signedIn, extras);
                var tab = VideoListProto.Root.parseFrom(result).getContents(0).getBrowseData(0)
                        .getTab(0).getTabRender(0).getContentsEntry(0).getContentArray(0);
                check(tab.getCCount() == (client2019 ? 3 : 1), "only 2019 Home has native controls");
                var feed = tab.getC(client2019 ? 2 : 0);
                check(feed.getSectionCount() == 2, "feed videos retained");
                check(feed.getSection(0).getIcsContent(0).getVideo(0).getVideoId().equals("one")
                        && feed.getSection(1).getIcsContent(0).getVideo(0).getVideoId().equals("two"),
                        "feed order retained");
                if (!client2019) continue;
                var section = tab.getC(1).getSection(0);
                check(section.getIcsContentCount() == 1, "one native horizontal row");
                var contents = section.getIcsContent(0);
                check(contents.getAccountLinkCount() == 0, "no gray-tinted compact links");
                byte[] buttons = contents.getHorizontalButtons();
                // aqwb's APK message descriptor encodes its button field as U+EB11, U+1F11.
                int apkButtonField = (0xEB11 & 0x1FFF) | (0x1F11 << 13);
                byte[] music = field(field(buttons, 1), apkButtonField);
                byte[] originals = field(field(buttons, 1, 1), apkButtonField);
                check(music != null && originals != null, "APK button wrapper field");
                check(field(buttons, 1, 2) == null, "exactly two buttons");
                check(stringField(field(field(music, 5), 1), 1).equals("Music app")
                        && integer(field(music, 8), 1) == 448, "Music title and native red icon");
                check(stringField(field(field(originals, 5), 1), 1).equals("Originals")
                        && integer(field(originals, 8), 1) == 401, "Originals title and native red icon");
                check(integer(music, 1) == 17 && integer(originals, 1) == 17,
                        "native transparent button backdrop");
                check(field(buttons, 2) == null && field(music, 20) == null,
                        "native theme without custom tint or palette");
                byte[] separator = field(section.toByteArray(), 10);
                check(integer(separator, 1) == 1, "explicit separator layout");
                ProtoReader separatorReader = new ProtoReader(separator, 0, separator.length);
                while (separatorReader.hasMore()) {
                    int tag = separatorReader.readTag();
                    if ((tag >>> 3) == 2) check(separatorReader.readFixed32() == 0, "no thick divider");
                    else separatorReader.skip(tag);
                }
                byte[] deep = VideoListProto.BrowseNavigation.parseFrom(field(music, 9)).getAppDeepLink();
                check(stringField(deep, 1).equals("com.google.android.apps.youtube.music"), "Music package");
                check(stringField(deep, 2).equals("https://music.youtube.com/"), "Music URI");
                fallback(deep, 4);
                check(field(deep, 5) == null, "fallback is not invoked twice");
                check(Arrays.equals(contents.toByteArray(), VideoListProto.ItemSectionRenderer.IcsContents
                        .parseFrom(contents.toByteArray()).toByteArray()), "native row survives round trip");
                var originalsNavigation = VideoListProto.BrowseNavigation.parseFrom(field(originals, 9));
                check(originalsNavigation.getData().getBrowseId().equals("UCqVDpXKLmKeBU_yyt_QkItQ")
                        && originalsNavigation.getData().getCanonicalBaseUrl()
                        .equals("/channel/UCqVDpXKLmKeBU_yyt_QkItQ"), "Originals channel navigation");
                byte[] cloud = tab.getC(0).getChipCloud();
                byte[] all = field(field(cloud, 1), 91394224);
                byte[] baking = field(field(cloud, 1, 1), 91394224);
                check(integer(cloud, 5) == 1 && integer(field(all, 1), 1) == 6, "native scrolling filter backdrop");
                check(integer(all, 9) == 1 && integer(baking, 9) == 0, "All selected by default");
                var allNavigation = VideoListProto.BrowseNavigation.parseFrom(field(all, 3));
                check(allNavigation.getData().getBrowseId().equals("FEwhat_to_watch")
                        && allNavigation.getData().getParams().isEmpty(), "All restores Home");
                var bakingNavigation = VideoListProto.BrowseNavigation.parseFrom(field(baking, 3));
                check(bakingNavigation.getData().getParams().equals("vtphome:Baking"), "topic filter endpoint");
                check(Arrays.equals(tab.getC(0).toByteArray(), VideoListProto.Root.ResponseBody
                        .SingleColumnBrowseResultsRenderer.Tabs.TabRenderer.ContentEntry.ContentData.ContentActualData
                        .parseFrom(tab.getC(0).toByteArray()).toByteArray()), "chip cloud round trip");
            }
        }
        HomeExtras selected = homeTopicExtras("Movies", new Config());
        check(selected.topics.equals(Arrays.asList("Baking", "DIY Projects", "Recently Uploaded",
                "Music", "Gaming", "News", "Movies")), "fixed ordered topics without search history");
        byte[] selectedCloud = homeTopics(selected).getChipCloud();
        check(integer(field(field(selectedCloud, 1), 91394224), 9) == 0
                && integer(field(field(selectedCloud, 1, 7), 91394224), 9) == 1, "selected topic chip");
        String[] labels = {"All", "Baking", "DIY Projects", "Recently Uploaded", "Music", "Gaming", "News", "Movies"};
        for (int i = 0; i < labels.length; i++) {
            byte[] chip = field(field(selectedCloud, 1, i), 91394224);
            check(stringField(field(field(chip, 2), 1), 1).equals(labels[i]), "chip order and label");
        }
        check(field(selectedCloud, 1, labels.length) == null, "no search-history chips");
        InnertubeEndpoint.availableTopics = Arrays.asList(
                new InnertubeEndpoint.HomeTopic("Woodworking", "home-filter-token"),
                new InnertubeEndpoint.HomeTopic("Space", ""));
        YoutubeiResponses.HomeExtras dynamic = homeTopicExtras("Woodworking", new Config());
        check(dynamic.topics.equals(Arrays.asList("Woodworking", "Space"))
                && dynamic.topicParams.get("Woodworking").equals("home-filter-token"),
                "chips and browse filters come from YouTube");
        byte[] dynamicCloud = homeTopics(dynamic).getChipCloud();
        check(stringField(field(field(field(field(dynamicCloud, 1, 1), 91394224), 2), 1), 1)
                .equals("Woodworking"), "fetched chip is rendered natively");
        client2019 = true;
        InnertubeEndpoint.browsedParams = "";
        routedTopic("FEwhat_to_watch", new Request("vtphome:Woodworking"));
        check(InnertubeEndpoint.browsedParams.equals("home-filter-token"),
                "fetched chip uses YouTube browse filter");
        InnertubeEndpoint.availableTopics = new ArrayList<InnertubeEndpoint.HomeTopic>();
        YoutubeiResponses.HomeExtras unavailable = homeTopicExtras("", new Config());
        check(unavailable.topics.equals(Arrays.asList(
                "Music", "Gaming", "News", "Sports", "Live", "Comedy", "Entertainment")),
                "failed Home chip fetch uses the functional fork defaults");
        check(field(field(homeTopics(unavailable).getChipCloud(), 1), 91394224) != null,
                "fallback chips render natively");
        InnertubeEndpoint.availableTopics = Arrays.asList(
                new InnertubeEndpoint.HomeTopic("Baking", ""), new InnertubeEndpoint.HomeTopic("DIY Projects", ""),
                new InnertubeEndpoint.HomeTopic("Recently Uploaded", ""), new InnertubeEndpoint.HomeTopic("Music", ""),
                new InnertubeEndpoint.HomeTopic("Gaming", ""), new InnertubeEndpoint.HomeTopic("News", ""),
                new InnertubeEndpoint.HomeTopic("Movies", ""));
        client2019 = true;
        List<InnertubeEndpoint.Video> many = Arrays.asList(
                new InnertubeEndpoint.Video("1"), new InnertubeEndpoint.Video("2"),
                new InnertubeEndpoint.Video("3"), new InnertubeEndpoint.Video("4"),
                new InnertubeEndpoint.Video("5"), new InnertubeEndpoint.Video("6"),
                new InnertubeEndpoint.Video("7"));
        HomeExtras withPosts = homeTopicExtras("", new Config());
        withPosts.posts.add(new ChannelEndpoint.Post());
        withPosts.posts.add(new ChannelEndpoint.Post());
        withPosts.posts.add(new ChannelEndpoint.Post());
        var mixed = VideoListProto.Root.parseFrom(home(14, many, many, 0, Collections.emptyMap(),
                false, withPosts)).getContents(0).getBrowseData(0).getTab(0).getTabRender(0)
                .getContentsEntry(0).getContentArray(0).getC(2);
        check(mixed.getSectionCount() == 9, "one post after every three videos");
        for (int i = 0; i < 9; i++) {
            var item = mixed.getSection(i).getIcsContent(0);
            if (i == 3 || i == 7) check(item.getPostCount() == 1, "native post position");
            else check(item.getVideoCount() == 1, "video order preserved around posts");
        }
        withPosts.posts.clear();
        withPosts.posts.add(new ChannelEndpoint.Post());
        mixed = VideoListProto.Root.parseFrom(home(14, many, many, 0, Collections.emptyMap(),
                false, withPosts)).getContents(0).getBrowseData(0).getTab(0).getTabRender(0)
                .getContentsEntry(0).getContentArray(0).getC(2);
        check(mixed.getSectionCount() == 8 && mixed.getSection(3).getIcsContent(0).getPostCount() == 1,
                "remaining videos retained when posts run out");
        byte[] filtered = routedTopic("FEwhat_to_watch", new Request("vtphome:Baking"));
        check(InnertubeEndpoint.searched.equals("Baking"), "topic selection actually searches");
        var filteredData = VideoListProto.Root.parseFrom(filtered).getContents(0).getBrowseData(0)
                .getTab(0).getTabRender(0).getContentsEntry(0).getContentArray(0);
        check(filteredData.getC(2).getSection(0).getIcsContent(0).getVideo(0).getVideoId().equals("filtered"),
                "filtered videos replace Home");
        check(integer(field(field(filteredData.getC(0).getChipCloud(), 1, 1), 91394224), 9) == 1,
                "routed selection survives response");
        InnertubeEndpoint.searched = "";
        int searchesBeforeRefresh = InnertubeEndpoint.searchCount;
        check(Arrays.equals(filtered, routedTopic("FEwhat_to_watch", new Request("vtphome:Baking")))
                && InnertubeEndpoint.searchCount == searchesBeforeRefresh + 1,
                "refresh fetches topic results instead of serving a cached page");
        routedTopic("FEwhat_to_watch", new Request("vtphome:Music"));
        check(InnertubeEndpoint.searched.equals("Music"), "different topic does not reuse cache");
        routedTopic("FEwhat_to_watch", new Request("vtphome:Recently Uploaded"));
        check(InnertubeEndpoint.searched.equals("recent"), "recent uses upload-date sorting");
        Config.shortcuts = false;
        var noShortcuts = VideoListProto.Root.parseFrom(routedTopic("FEwhat_to_watch", new Request("vtphome:Baking")))
                .getContents(0).getBrowseData(0).getTab(0).getTabRender(0).getContentsEntry(0).getContentArray(0);
        check(noShortcuts.getCCount() == 2 && noShortcuts.getC(1).getSectionCount() == 1,
                "disabled row removed from filtered Home including cached responses");
        var plain = VideoListProto.Root.parseFrom(home(14, videos, videos, 0, Collections.emptyMap(),
                false, homeTopicExtras("", new Config()))).getContents(0).getBrowseData(0)
                .getTab(0).getTabRender(0).getContentsEntry(0).getContentArray(0);
        check(plain.getCCount() == 2 && plain.getC(0).getChipCloud() != null, "disabled row leaves chips and feed");
        Config.shortcuts = true;
        var restored = VideoListProto.Root.parseFrom(routedTopic("FEwhat_to_watch", new Request("vtphome:Baking")))
                .getContents(0).getBrowseData(0).getTab(0).getTabRender(0).getContentsEntry(0).getContentArray(0);
        check(restored.getCCount() == 3 && restored.getC(1).getSection(0).getIcsContent(0)
                .getHorizontalButtons() != null, "re-enabled row restored from correct cache");
        check(routedTopic("FEtrending", new Request("vtphome:Baking")) == null
                && routedTopic("FEwhat_to_watch", new Request("")) == null, "Home-only routing and All");
        client2019 = false;
        check(routedTopic("FEwhat_to_watch", new Request("vtphome:Baking")) == null, "other clients unchanged");
        client2019 = true;
        try {
            routedTopic("FEwhat_to_watch", new Request("vtphome:"));
            throw new AssertionError("invalid topic accepted");
        } catch (IllegalArgumentException expected) {}
        try {
            routedTopic("FEwhat_to_watch", new Request("vtphome:Space"));
            throw new AssertionError("historical search accepted");
        } catch (IllegalArgumentException expected) {}
        InnertubeEndpoint.fail = true;
        try {
            routedTopic("FEwhat_to_watch", new Request("vtphome:DIY Projects"));
            throw new AssertionError("search failure swallowed");
        } catch (Exception expected) { check(expected.getMessage().equals("search unavailable"), "surface errors"); }
        InnertubeEndpoint.fail = false;
        InnertubeEndpoint.empty = true;
        var emptyData = VideoListProto.Root.parseFrom(routedTopic("FEwhat_to_watch", new Request("vtphome:DIY Projects")))
                .getContents(0).getBrowseData(0).getTab(0).getTabRender(0).getContentsEntry(0).getContentArray(0);
        check(emptyData.getC(2).getSection(0).getIcsContent(0).getMessage(0)
                .getText().getRun(0).getText().equals("No videos found"), "native empty state");
    }
}
"""

parser_java = """
class HomeTopicsParserCheck {
    static class HomeTopic {
        final String title;
        final String params;
        HomeTopic(String title, String params) { this.title = title; this.params = params; }
    }
    static void collectObjects(Object node, String key, java.util.List<JSONObject> result, int limit) {
        if (result.size() >= limit) return;
        if (node instanceof JSONObject) {
            JSONObject object = (JSONObject) node;
            JSONObject found = object.optJSONObject(key);
            if (found != null) result.add(found);
            java.util.Iterator<String> names = object.keys();
            while (names.hasNext() && result.size() < limit)
                collectObjects(object.opt(names.next()), key, result, limit);
        } else if (node instanceof JSONArray) {
            JSONArray array = (JSONArray) node;
            for (int i = 0; i < array.length() && result.size() < limit; i++)
                collectObjects(array.opt(i), key, result, limit);
        }
    }
""" + extract_innertube("    private static List<HomeTopic> parseHomeTopics(") + "\n" + \
    extract_innertube("    private static String homeChipTitle(") + "\n" + \
    extract_innertube("    private static String runs(") + """
    static void check(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }
    static JSONObject chip(String wrapper, String label, String params, boolean simpleText) {
        JSONObject text = simpleText
                ? new JSONObject().put("content", label)
                : new JSONObject().put("runs", new JSONArray().put(new JSONObject().put("text", label)));
        JSONObject navigation = new JSONObject().put("browseEndpoint", new JSONObject()
                .put("browseId", "FEwhat_to_watch").put("params", params));
        return new JSONObject().put(wrapper, new JSONObject().put("text", text)
                .put("navigationEndpoint", navigation));
    }
    public static void main(String[] args) {
        JSONObject feedBar = new JSONObject().put("feedFilterChipBarRenderer",
                new JSONObject().put("contents", new JSONArray()
                        .put(chip("chipCloudChipRenderer", "All", "", false))
                        .put(chip("chipCloudChipRenderer", "Gaming", "filter-gaming", false))
                        .put(chip("chipCloudChipRenderer", "Gaming", "duplicate", false))));
        List<HomeTopic> topics = parseHomeTopics(feedBar);
        check(topics.size() == 1 && topics.get(0).title.equals("Gaming")
                && topics.get(0).params.equals("filter-gaming"),
                "feed filter chip bar skips All and deduplicates");
        JSONObject viewModel = new JSONObject().put("chips", new JSONArray()
                .put(chip("chipViewModel", "Music", "filter-music", true)));
        topics = parseHomeTopics(new JSONObject().put("chipCloudViewModel", viewModel));
        check(topics.size() == 1 && topics.get(0).title.equals("Music")
                && topics.get(0).params.equals("filter-music"), "view-model chip parsing");
        JSONObject wrongDestination = chip("chipCloudChipRenderer", "Channel", "not-home", false)
                .optJSONObject("chipCloudChipRenderer");
        wrongDestination.optJSONObject("navigationEndpoint").optJSONObject("browseEndpoint")
                .put("browseId", "UCchannel");
        topics = parseHomeTopics(new JSONObject().put("chipCloudRenderer",
                new JSONObject().put("chips", new JSONArray()
                        .put(new JSONObject().put("chipCloudChipRenderer", wrongDestination)))));
        check(topics.size() == 1 && topics.get(0).params.isEmpty(),
                "non-Home chip params are not used for Home filtering");
    }
}
"""

with tempfile.TemporaryDirectory() as directory:
    directory = Path(directory)
    test = directory / "HomeShortcutsCheck.java"
    test.write_text(java + parser_java)
    log = directory / "android/util/Log.java"
    log.parent.mkdir(parents=True)
    log.write_text("package android.util; public class Log { "
                   "public static int w(String t, String m, Throwable e) { return 0; } "
                   "public static int i(String t, String m) { return 0; } }")
    json_dir = directory / "org/json"
    json_dir.mkdir(parents=True)
    (json_dir / "JSONObject.java").write_text(
        "package org.json; import java.util.*; public class JSONObject { "
        "private final Map<String,Object> values = new LinkedHashMap<>(); "
        "public JSONObject put(String key,Object value) { values.put(key,value); return this; } "
        "public JSONObject optJSONObject(String key) { Object v=values.get(key); return v instanceof JSONObject?(JSONObject)v:null; } "
        "public JSONArray optJSONArray(String key) { Object v=values.get(key); return v instanceof JSONArray?(JSONArray)v:null; } "
        "public String optString(String key,String fallback) { Object v=values.get(key); return v instanceof String?(String)v:fallback; } "
        "public Object opt(String key) { return values.get(key); } "
        "public boolean has(String key) { return values.containsKey(key); } "
        "public Iterator<String> keys() { return values.keySet().iterator(); } }")
    (json_dir / "JSONArray.java").write_text(
        "package org.json; import java.util.*; public class JSONArray { "
        "private final List<Object> values = new ArrayList<>(); "
        "public JSONArray put(Object value) { values.add(value); return this; } "
        "public int length() { return values.size(); } "
        "public Object opt(int index) { return index>=0&&index<values.size()?values.get(index):null; } "
        "public JSONObject optJSONObject(int index) { Object v=opt(index); return v instanceof JSONObject?(JSONObject)v:null; } }")
    subprocess.run(["javac", "-d", str(directory), *(str(p) for p in proto_dir.glob("*.java")),
                    str(log), str(json_dir / "JSONObject.java"), str(json_dir / "JSONArray.java"),
                    str(test)], check=True)
    subprocess.run(["java", "-cp", str(directory), "HomeShortcutsCheck"], check=True)
    subprocess.run(["java", "-cp", str(directory), "HomeTopicsParserCheck"], check=True)
