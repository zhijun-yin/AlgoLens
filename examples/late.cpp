#include "window_runner.hpp"

// 错误演示，遗漏了队首过期判断中的等号。
vector<int> solve(const vector<int>& a, int k, long long& comparisons) {
    deque<int> q;
    vector<int> out;
    for (int i = 0; i < static_cast<int>(a.size()); ++i) {
        while (!q.empty() && q.front() < i - k) q.pop_front();
        while (!q.empty()) {
            ++comparisons;
            if (a[q.back()] < a[i]) break;
            q.pop_back();
        }
        q.push_back(i);
        if (i >= k - 1) out.push_back(a[q.front()]);
    }
    return out;
}
