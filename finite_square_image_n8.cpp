#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>

static bool connected(const uint32_t code, int n) {
    int g[8];
    uint32_t x = code;
    int parent[8];
    for (int i = 0; i < n; ++i) {
        g[i] = x % n;
        x /= n;
        parent[i] = i;
    }
    auto find = [&](int a) {
        while (parent[a] != a) {
            parent[a] = parent[parent[a]];
            a = parent[a];
        }
        return a;
    };
    for (int i = 0; i < n; ++i) {
        int a = find(i), b = find(g[i]);
        if (a != b) parent[a] = b;
    }
    int r = find(0);
    for (int i = 1; i < n; ++i) if (find(i) != r) return false;
    return true;
}

static bool constant_on_image(const uint32_t code, int n) {
    int g[8];
    uint32_t x = code;
    for (int i = 0; i < n; ++i) {
        g[i] = x % n;
        x /= n;
    }
    for (int i = 1; i < n; ++i) if (g[i] != g[0]) return false;
    return true;
}

int main(int argc, char** argv) {
    const int n = argc > 1 ? std::stoi(argv[1]) : 8;
    uint64_t total = 1;
    for (int i = 0; i < n; ++i) total *= n;
    std::vector<uint32_t> squares;
    squares.reserve(static_cast<size_t>(total));
    int f[10], g[10];
    for (uint64_t code = 0; code < total; ++code) {
        uint64_t x = code;
        for (int i = 0; i < n; ++i) {
            f[i] = x % n;
            x /= n;
        }
        uint32_t gc = 0;
        uint32_t mul = 1;
        for (int i = 0; i < n; ++i) {
            g[i] = f[f[i]];
            gc += g[i] * mul;
            mul *= n;
        }
        squares.push_back(gc);
    }
    std::sort(squares.begin(), squares.end());
    uint64_t distinct = 0, connectedDistinct = 0;
    uint64_t maxRoots = 0, maxTargets = 0, maxConstantTargets = 0;
    uint32_t maxExample = 0;
    size_t i = 0;
    while (i < squares.size()) {
        size_t j = i + 1;
        while (j < squares.size() && squares[j] == squares[i]) ++j;
        uint64_t count = j - i;
        uint32_t code = squares[i];
        ++distinct;
        if (connected(code, n)) ++connectedDistinct;
        if (count > maxRoots) {
            maxRoots = count;
            maxTargets = 1;
            maxExample = code;
            maxConstantTargets = constant_on_image(code, n) ? 1 : 0;
        } else if (count == maxRoots) {
            ++maxTargets;
            if (constant_on_image(code, n)) ++maxConstantTargets;
        }
        i = j;
    }
    std::cout << "N=" << n << " total_maps=" << total
              << " targets_with_root=" << distinct
              << " connected_targets_with_root=" << connectedDistinct
              << " max_roots_for_one_target=" << maxRoots
              << " number_of_maximizers=" << maxTargets
              << " constant_maximizers=" << maxConstantTargets
              << " max_example_code=" << maxExample << "\n";
    std::cout << "max_example_sequence=";
    uint32_t x = maxExample;
    for (int i = 0; i < n; ++i) {
        std::cout << (x % n) << (i + 1 == n ? '\n' : ',');
        x /= n;
    }
    return 0;
}
