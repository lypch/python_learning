import asyncio


def main():
    loop = asyncio.get_event_loop()

    # 方法1，创建一个future
    # loop = asyncio.new_event_loop()
    fut = loop.create_future()

    # # 方法2，创建一个future
    # asyncio.Future(loop=loop)

    # 当前是没有完成状态
    print(fut.done())

    # 正常的情况下
    # # 通过下面的方法来完成，并且传递信息
    fut.set_result({"Hello": "World"})

    # # 获取future的状态，此时是已经完成，并且读取完成时候传递的消息
    # print(fut.done(), fut.result())

    # 异常的情况下，设置异常，此时也会完成，并且传递信息
    # fut.set_exception(ValueError("Type Exception"))
    # 异常的时候，如果再次读取result，会引发异常，这个异常就是正常的异常内容
    # print(fut.done(), fut.result())
    # 而正确的使用异常exception()就能正常的读取异常信息
    # print(fut.done(), fut.exception())


    # Future取消
    # fut.cancel('不等了')

    # 以下是常用的做法，尝试读取，如果有异常，再读取异常
    # try:
    #     print(fut.done(), fut.result())
    # except asyncio.exceptions.CancelledError:
    #     print(fut.done(), fut.cancelled())
    # except Exception as ex:
    #     print(fut.exception())



    # Future 注册回调

    def on_done(f: asyncio.Future)-> None:
        try:
            print(f.done(), f.result())
        except asyncio.exceptions.CancelledError:
            print(f.done())
        except Exception as ex:
            print(f.exception())
        finally:
            loop = asyncio.get_event_loop()
            loop.stop()

    # 注册回调函数
    # 完成的时候，把这个程序放到事件循环的ready队列，等待事件循环调度执行
    fut.add_done_callback(on_done)

def run(func):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.call_soon(func)
    loop.run_forever()


run(main)