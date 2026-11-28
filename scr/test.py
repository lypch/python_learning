# from ti_api_auth import AuthenticationSettings
# from ti_api_auth import generate_encryption_key, generate_signing_secret, hash_token
# from ti_api_auth import create_credential, GeneratedCredential
# setting = AuthenticationSettings(encryption_key=generate_encryption_key())
# # print(setting)

# credential:GeneratedCredential = create_credential(username='oms', encryption_key=generate_encryption_key())

# print(credential)

# class RadiusDecorator:
#     def __set__(self, instance, value):
#         # 数据型描述器的实例
#         # 属性类的实例
#         # 属性值
#         instance._radius = value

#     def __get__(self, instance, owner):
#         # 数据型描述器的实例
#         # 属性类的实例
#         # 类
#         return instance._radius
    
#     def __delete__(self, instance):
#         raise AttributeError("不能删除属性")

class MyProperty:
    pass


class Circle:
    # radius = RadiusDecorator()
    radius = MyProperty()


circle = Circle()
# circle.radius = 5

print(circle.radius)

del circle.radius