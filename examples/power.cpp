#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int t;
    if (!(cin >> t)) return 2;
    while (t--) {
        string s;
        if (!(cin >> s)) return 2;
        int n = s.size();
        vector<int> pi(n);
        for (int i = 1; i < n; ++i) {
            int j = pi[i - 1];
            while (j && s[i] != s[j]) j = pi[j - 1];
            if (s[i] == s[j]) ++j;
            pi[i] = j;
        }
        int p = n - pi.back();
        cout << (n % p ? 1 : n / p) << '\n';
    }
}
