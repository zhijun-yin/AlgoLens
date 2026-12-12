#include <algorithm>
#include <iostream>
#include <vector>
using namespace std;

long long count_pairs(vector<int>& a, vector<int>& temp, int l, int r) {
    if (r - l < 2) return 0;
    int m = (l+r)/2;
    long long ans = count_pairs(a, temp, l, m) + count_pairs(a, temp, m, r);
    int i = l, j = m;
    for (int u = l; u < r; ++u) {
        if (j == r || (i < m && a[i] <= a[j])) temp[u] = a[i++];
        else {
            temp[u] = a[j++];
            ans += m-i;
        }
    }
    copy(temp.begin()+l, temp.begin()+r, a.begin()+l);
    return ans;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t;
    if (!(cin >> t)) return 2;
    while (t--) {
        int n;
        if (!(cin >> n) || n < 1) return 2;
        vector<int> a(n), temp(n);
        for (int& x : a) if (!(cin >> x)) return 2;
        cout << count_pairs(a, temp, 0, n) << '\n';
    }
}
