import asyncio


# # 创建一个新的事件循环对象
loop = asyncio.new_event_loop()

def my_ready_callback():
    print("This is an example to delay 1 second")

def stop():
    print('stop')
    asyncio.get_event_loop().stop()

loop.call_later(1, my_ready_callback)
loop.call_later(4, stop)


loop.run_forever()

print('Over')

# # # 绑定事件循环到当前线程
# asyncio.set_event_loop(loop)

# # # 获取当前线程的事件循环
# current_loop = asyncio.get_event_loop()

# print(type(loop))

# print("Current Event Loop:", current_loop)


# # 移除事件循环绑定。
# asyncio.set_event_loop(None)

# print(inspect.getsource(loop.run_forever))

# # 运行事件循环。
# # 陷入死循环，除非循环终止，否则后续代码永远无法得到运行。
# # current_loop.run_forever()

# # 停止事件循环
# # current_loop.stop()


# asyncio.windows_events.ProactorEventLoop