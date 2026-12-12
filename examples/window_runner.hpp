#pragma once
#include <chrono>
#include <deque>
#include <iostream>
#include <vector>
using namespace std;

// 计数口径只含窗口内候选值的大小比较，不计下标和循环控制。
vector<int> solve(const vector<int>& a, int k, long long& comparisons);

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t;
    if (!(cin >> t) || t < 1) return 2;
    const bool measure = t == 1;
    while (t--) {
        int n, k;
        if (!(cin >> n >> k) || k < 1 || k > n) return 2;
        vector<int> a(n);
        for (auto& x : a) if (!(cin >> x)) return 2;
        long long comparisons = 0;
        auto start = chrono::steady_clock::now();
        auto result = solve(a, k, comparisons);
        auto ns = chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now() - start).count();
        if (measure) cerr << "ALGOLENS " << ns << ' ' << comparisons << " 0\n";
        for (size_t i = 0; i < result.size(); ++i) {
            if (i) cout << ' ';
            cout << result[i];
        }
        cout << '\n';
    }
}
