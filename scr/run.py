import asyncio

def run(main):
    # 创建一个新的事件循环
    loop = asyncio.new_event_loop()
    # 绑定事件循环到当前线程
    asyncio.set_event_loop(loop)
    # 把 main 放入 队列
    loop.call_soon(main)
    # 开启事件循环
    loop.run_forever()
