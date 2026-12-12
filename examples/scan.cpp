#include "window_runner.hpp"

vector<int> solve(const vector<int>& a, int k, long long& comparisons) {
    vector<int> out;
    for (int i = k - 1; i < static_cast<int>(a.size()); ++i) {
        int best = a[i];
        for (int j = i - k + 1; j < i; ++j) {
            ++comparisons;
            best = min(best, a[j]);
        }
        out.push_back(best);
    }
    return out;
}
