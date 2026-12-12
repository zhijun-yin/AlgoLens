#include "../src/runner.hpp"

static void sift(std::vector<int>& a, int root, int size, Stats& stats) {
    while (2 * root + 1 < size) {
        int child = 2 * root + 1;
        if (child + 1 < size && stats.less(a[child], a[child + 1])) ++child;
        if (!stats.less(a[root], a[child])) break;
        stats.exchange(a[root], a[child]);
        root = child;
    }
}

void solve(std::vector<int>& a, Stats& stats) {
    const int n = static_cast<int>(a.size());
    for (int i = n / 2 - 1; i >= 0; --i) sift(a, i, n, stats);
    for (int end = n - 1; end > 0; --end) {
        stats.exchange(a[0], a[end]);
        sift(a, 0, end, stats);
    }
}
