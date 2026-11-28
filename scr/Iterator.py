# 1. 只要实现了__iter__和__next__的方法就是一个迭代器
# 2. __iter__必须返回一个迭代器，所以只能是自己
# 3. 斐波那契数列迭代器
# 4. 只要一个对象，实现了__iter__, 且返回一个贴带起，那么就是迭代对象，
# 迭代器一定是可迭代对象
# 为什么一定要弄一个可迭代对象出来呢？
# 可能是这么一个原因，因为迭代器是不能够回去的。所以我们很有可能会把可迭代对象来生成一个可迭代器。
# 可迭代对象只负责创建迭代器。

# 这是一个可迭代对象 = 实现了iter方法，且这个方法返回一个迭代器。

# 首先我准备实现一个倒计时的迭代器。
class CountdownIterator:
    def __init__(self, start) -> None:
        self.start = start + 1
        pass
    def __iter__(self):
        return self

    def __next__(self):
        if self.start <= 0:
            raise StopIteration

        self.start -= 1
        return self.start

# 然后实现一个countdown的可迭代对象。
class Countdown:
    def __init__(self, start) -> None:
        self.start = start 

    def __iter__(self):
        return  (self.start)


# 生成器其实就是一个迭代器，它是迭代器的简单写法。
# 生成器其实就是一个生成器函数。
# 知道这个是生成器函数呢？
# 只要函数当中包含一个yield，那么它就是一个生成器函数。生成器函数调用的时候，会返回一个生成器。
# 函数调用的时候。不会实际执行函数代码
# 生成器本身就是一个迭代器。



from contextlib import contextmanager
@contextmanager
def a():
    try:
        yield 1
    except:
        raise
    finally:
        yield 1





