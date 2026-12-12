#pragma once
#include <algorithm>
#include <chrono>
#include <iostream>
#include <vector>

// 两个演示程序共享计数口径。普通 stdin 程序无需包含本文件。
struct Stats {
    long long comparisons = 0, swaps = 0;
    bool less(int x, int y) { ++comparisons; return x < y; }
    void exchange(int& x, int& y) {
        if (&x != &y) {
            ++swaps;
            std::swap(x, y);
        }
    }
};

void solve(std::vector<int>& a, Stats& s);

int main() {
    using Clock = std::chrono::steady_clock;
    std::ios::sync_with_stdio(false);
    int n;
    if (!(std::cin >> n) || n < 0) return 2;
    std::vector<int> a(n);
    for (int& x : a) if (!(std::cin >> x)) return 2;
    Stats s;
    const auto start = Clock::now();
    solve(a, s);
    const auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() - start).count();
    std::cerr << "ALGOLENS " << ns << ' ' << s.comparisons << ' ' << s.swaps << '\n';
    for (int x : a) std::cout << x << ' ';
    std::cout << '\n';
}
