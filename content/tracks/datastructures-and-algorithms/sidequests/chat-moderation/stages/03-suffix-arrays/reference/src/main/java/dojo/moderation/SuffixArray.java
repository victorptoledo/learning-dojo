package dojo.moderation;

import java.util.Arrays;

/** Suffix arrays and what they answer about repeated text. See README.md. */
public final class SuffixArray {
    private SuffixArray() {}

    /** The start positions of the suffixes of s in sorted order, in O(n log n) by prefix doubling. */
    public static int[] build(String s) {
        int n = s.length();
        int[] sa = new int[n];
        int[] rank = new int[n];
        int[] next = new int[n];
        for (int i = 0; i < n; i++) {
            sa[i] = i;
            rank[i] = s.charAt(i);
        }
        if (n <= 1) {
            return sa;
        }
        // Counting sorts by (rank[i], rank[i + k]), with rank -1 past the end.
        int[] count = new int[Math.max(n, 65536) + 1];
        int[] tmp = new int[n];
        sortBy(sa, tmp, count, rank, n, Math.max(n, 65536));
        for (int k = 1;; k <<= 1) {
            // sort by the second key: suffixes whose second half is empty come first
            int p = 0;
            for (int i = n - k; i < n; i++) {
                tmp[p++] = i;
            }
            for (int i = 0; i < n; i++) {
                if (sa[i] >= k) {
                    tmp[p++] = sa[i] - k;
                }
            }
            int classes = Math.max(n, 65536) + 1;
            Arrays.fill(count, 0, classes, 0);
            for (int i = 0; i < n; i++) {
                count[rank[i]]++;
            }
            for (int i = 1; i < classes; i++) {
                count[i] += count[i - 1];
            }
            for (int i = n - 1; i >= 0; i--) {
                sa[--count[rank[tmp[i]]]] = tmp[i];
            }
            next[sa[0]] = 0;
            for (int i = 1; i < n; i++) {
                int a = sa[i - 1];
                int b = sa[i];
                boolean same = rank[a] == rank[b]
                        && (a + k < n ? rank[a + k] : -1) == (b + k < n ? rank[b + k] : -1);
                next[b] = next[a] + (same ? 0 : 1);
            }
            System.arraycopy(next, 0, rank, 0, n);
            if (rank[sa[n - 1]] == n - 1) {
                return sa;
            }
        }
    }

    private static void sortBy(int[] sa, int[] tmp, int[] count, int[] key, int n, int max) {
        Arrays.fill(count, 0, max + 1, 0);
        for (int i = 0; i < n; i++) {
            count[key[i]]++;
        }
        for (int i = 1; i <= max; i++) {
            count[i] += count[i - 1];
        }
        for (int i = n - 1; i >= 0; i--) {
            tmp[--count[key[i]]] = i;
        }
        System.arraycopy(tmp, 0, sa, 0, n);
    }

    /** lcp[i] = the longest common prefix of suffixes sa[i - 1] and sa[i]; lcp[0] = 0 (Kasai). */
    public static int[] lcp(String s, int[] sa) {
        int n = s.length();
        int[] rank = new int[n];
        for (int i = 0; i < n; i++) {
            rank[sa[i]] = i;
        }
        int[] lcp = new int[n];
        int h = 0;
        for (int i = 0; i < n; i++) {
            if (rank[i] > 0) {
                int j = sa[rank[i] - 1];
                while (i + h < n && j + h < n && s.charAt(i + h) == s.charAt(j + h)) {
                    h++;
                }
                lcp[rank[i]] = h;
                if (h > 0) {
                    h--;
                }
            } else {
                h = 0;
            }
        }
        return lcp;
    }

    /** The number of different non-empty substrings of s. */
    public static long distinctSubstrings(String s) {
        int[] lcp = lcp(s, build(s));
        long n = s.length();
        long total = n * (n + 1) / 2;
        for (int value : lcp) {
            total -= value;
        }
        return total;
    }

    /**
     * The longest string that occurs in both a and b; among the longest, the one that starts
     * earliest in a. "" when they share no character.
     */
    public static String longestCommon(String a, String b) {
        if (a.indexOf('\u0000') >= 0 || b.indexOf('\u0000') >= 0) {
            throw new IllegalArgumentException("texts must not contain U+0000");
        }
        String joined = a + '\u0000' + b;
        int[] sa = build(joined);
        int[] lcp = lcp(joined, sa);
        int split = a.length();
        // The longest common length is the largest LCP of two neighbours from different texts.
        int best = 0;
        for (int i = 1; i < sa.length; i++) {
            if ((sa[i - 1] < split) != (sa[i] < split)) {
                best = Math.max(best, lcp[i]);
            }
        }
        if (best == 0) {
            return "";
        }
        // Neighbours with LCP >= best form blocks that share the same first `best` characters;
        // a block with suffixes of both texts is a common string. Keep the earliest start in a.
        int bestStart = Integer.MAX_VALUE;
        int blockStart = Integer.MAX_VALUE;
        boolean blockHasB = false;
        for (int i = 0; i <= sa.length; i++) {
            if (i == sa.length || i == 0 || lcp[i] < best) {
                if (blockHasB && blockStart < bestStart) {
                    bestStart = blockStart;
                }
                blockStart = Integer.MAX_VALUE;
                blockHasB = false;
            }
            if (i < sa.length) {
                if (sa[i] < split) {
                    blockStart = Math.min(blockStart, sa[i]);
                } else if (sa[i] > split) {
                    blockHasB = true;
                }
            }
        }
        return a.substring(bestStart, bestStart + best);
    }
}
