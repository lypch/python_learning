# 01 __name__：Python 如何知道当前模块的名称？

## 1. __name__ 是什么？

Python 在加载模块时，会自动为这个模块设置一个 __name__ 的变量，它的值是一个字符串，用来标识这个模块在当前执行方式下的名称。

例如，你有一个文件：

```
project/
└── example.py
```

文件内容：

```python
print(__name__)
```

如果直接执行：
```bash
python example.py
```
结果是

```bash
__main__
```
因为是这个文件直接作为入口运行的模块，所以说它的name是__main__。这个是Python对直接作为程序入口执行的模块的一个特殊约定。

如果它是被其他模块正常导入的，那么 __main__ 通常就是它模块导入的名称。

## 2. 如果是作为一个包

假设有下面的结构

```
project/
├── main.py
└── myapp/
    └── management/
        └── app_permission_init.py
```

文件 app_permission_init.py 的内容：

```python
print(__name__)
```

main.py 的内容是
```python
import myapp.management.app_permission_init
```

这个时候直接运行:
```bash
python main.py
```

输出：
```
myapp.management.app_permission_init

```

导入的包的名称，是完整导入名称。


# 02 __file__ : Python 如何知道模块所在的文件

* __file__ 表示什么？
* 他和上一节的 __name__ 有什么区别？
* 如何在实际的 Python 项目中使用它

## 1 __file__ 是什么？

对于从文件加载的普通 Python 模块，Python 通常还会设置一个变量：
```python
__file__
```
这个变量表示当前模块对应的文件路径

```bash
project/
├── main.py
└── utils/
    ├── __init__.py
    └── helper.py
```

在 helper.py 中写入
```python
print(__name__)
print(__file__)
```

假设这个项目位于 windows 系统的 d:\project 目录中。
当 main.py 导入 utils.helper 时，可能会输出：

```python
utils.helper
```

这两个变量回答的是不同的问题:

| 特殊变量 | 回答的问题 | 示例 |
| --- | --- | --- |
| `__name__` |我是什么模块？|tils.helper|
| `__file__` | 我来自哪个文件？| D:\project\utils\helper.py |

## 2. 为什么需要 __file__ ?

你的 Django 项目中有这样的目录：
```
myapp/
└── management/
    └── commands/
        ├── app_permission_init.py
        └── permissions.json
```

你希望在 app_permission_init.py 中读取同一目录下的 permissions.json。

你可能会这样写：

```python
with open("permissions.json", encoding="utf-8") as f:
    content = f.read()
```
这里有一个问题：

`open("permission.json")`默认相对于程序的当前工作目录查找文件，而不是相对于当前 Python 文件所在的目录。如果 Django 从其他目录骑电动，就可能找不到文件。

这个时候， `__file__` 就有实际价值了。

## 3. 使用 __file __ 定位文件

Python 标准库 `pathlib` 提供了一个 `Path` 类，可以方便的处理文件路径。

```python
from pathlib import Path

# 当前 Python 文件的绝对路径
current_file = Path(__file__).resolve()

# 当前 Python 文件所在的目录
current_dir = current_file.parent

# 同一目录下的配置文件
config_file = current_dir / "permissions.json"
```

> / 这个是 Path 特有的，重新实现了 `__truediv__()` 方法，完成了路径拼接

## 4. `__file__` 是否一定存在？
不一定
例如：
```python
import math

print(math.__file__)
```

常见的 CPython 环境中，`math` 是扩展模块，`__file__` 通常指向器编译后的扩展文件，而不是 `.py` 文件。
而且上面的代码会报错，因为没有 `__file__` 属性

所以，对于某些内置模块：

```python
import math,sys

print(hasattr(math, "__file__")) # False
print(hasattr(sys, "__file__")) # False
```

重点: `__file__` 通常表示模块的来源文件路径，但不是所有模块都有这个属性。


# 03 `__module__` : 一个类是在那个模块中定义的？

当我们拿到一个类时，如何知道他原本是在哪个模块中定义的？

## 1. `__module__` 是什么？

先看一个简单的类：
```python
class Person:
    pass

print(Person.__module__)
```


