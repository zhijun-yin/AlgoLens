#include "../src/runner.hpp"

// 故意选末元素作为轴。仅递归较短侧，长侧用循环，控制调用栈。
static void quick(std::vector<int>& a, int l, int r, Stats& stats) {
    while (r - l > 1) {
        const int pivot = a[r - 1];
        int mid = l;
        for (int j = l; j < r - 1; ++j)
            if (stats.less(a[j], pivot)) stats.exchange(a[mid++], a[j]);
        stats.exchange(a[mid], a[r - 1]);
        if (mid - l < r - 1 - mid) {
            quick(a, l, mid, stats);
            l = mid + 1;
        } else {
            quick(a, mid + 1, r, stats);
            r = mid;
        }
    }
}

void solve(std::vector<int>& a, Stats& stats) {
    quick(a, 0, static_cast<int>(a.size()), stats);
}
