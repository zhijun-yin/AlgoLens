#include <functional>
#include <iostream>
#include <queue>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t;
    if (!(cin >> t)) return 2;
    while (t--) {
        int n, m;
        if (!(cin >> n >> m) || n < 1 || m < 0) return 2;
        vector<vector<int>> edge(n+1);
        vector<int> degree(n+1);
        while (m--) {
            int u, v;
            if (!(cin >> u >> v) || u < 1 || u > n || v < 1 || v > n) return 2;
            edge[u].push_back(v);
            ++degree[v];
        }
        priority_queue<int,vector<int>,greater<int>> ready;
        for (int i = 1; i <= n; ++i) if (!degree[i]) ready.push(i);
        while (!ready.empty()) {
            int u = ready.top();
            ready.pop();
            cout << u << ' ';
            for (int v : edge[u]) if (!--degree[v]) ready.push(v);
        }
        cout << '\n';
    }
}
