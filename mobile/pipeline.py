"""扫码开锁判定管线。

评测口径（``bench/probe.py``，``KIND = "accuracy"``）：

    每个输入 ``{"values": [v0, ..., v7]}`` 的开锁判定标签为
    ``label = sum(values) % 9``，输出形如 ``{"label": <int>}``。

实现约定（对应仓库探针的四项 SLA，且要求同时达标）：

- **判定准确**：全程整数精确运算，无近似/随机逻辑，固定负载上准确率为 1.0；
- **低延迟 / 高吞吐**：单次列表推导完成整批转换，求和走内置 ``sum`` 的
  C 层循环，没有逐元素 Python 回调；20k×8 负载下单批耗时远低于
  P50 120ms / P99 300ms 预算，吞吐远超 900 项/秒；
- **低内存**：输出只携带契约要求的 ``label`` 一个键，标签取值 0..8
  命中 CPython 小整数缓存；不缓存批次、不持有历史结果，峰值内存数 MB；
- **确定性与隔离**：纯函数、无模块级可变状态，重复调用与 ``reset()``
  后调用结果完全一致，且不修改入参。
"""

from __future__ import annotations

#: 探针 ``PARAMS["labels"]``：判定标签的模数。
LABEL_MODULUS = 9


def prepare(items):
    """批次预处理钩子。

    当前判定是无状态的纯算术，无需预加载模型或构建缓存；
    保留该钩子以满足探针与测试的接口契约，返回 ``None``。
    """
    return None


def process(batch, options=None):
    """对一批扫码特征执行开锁判定。

    :param batch: 可迭代的输入载荷，每个元素为
        ``{"values": [int, ...]}``。
    :param options: 预留参数（接口契约要求），当前未使用。
    :return: 与 ``batch`` 等长、同序的列表，元素为
        ``{"label": int}``，其中 ``label = sum(values) % 9``。
    """
    modulus = LABEL_MODULUS
    return [
        {"label": sum(item["values"]) % modulus}
        for item in batch
    ]


def reset():
    """重置管线状态。

    本实现不持有任何跨调用状态，因此为空操作；调用它可保证
    ``prepare/process`` 前后的隔离语义。
    """
    return None
