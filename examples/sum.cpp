#include <iostream>

// 普通 stdin/stdout 程序。与 sum_cases.py 配合，无需插入计时代码。
int main() {
    int n;
    if (!(std::cin >> n)) return 2;
    long long total = 0;
    for (int i = 0, value; i < n; ++i) {
        if (!(std::cin >> value)) return 2;
        total += value;
    }
    std::cout << total << '\n';
}
