import base64
import struct
from io import BytesIO
from typing import Any, ClassVar

from javaobj import load

# Режим 2 протокола: тело — объект Java, сериализованный ObjectOutputStream
# и закодированный в base64. Сервер передаёт так номера сессий (java.lang.Long)
# и балансы (java.lang.Double). Поток для такого объекта — постоянный заголовок
# (описание класса и его суперкласса java.lang.Number) и 8 байт значения
# (big-endian). Заголовки сверены с ответами сервера HomeTask04Java.jar.
_JAVA_NUMBER_SUPERCLASS = (
    "7200106a6176612e6c616e672e4e756d626572"  # TC_CLASSDESC "java.lang.Number"
    "86ac951d0b94e08b"  # serialVersionUID
    "0200007870"  # SC_SERIALIZABLE, 0 полей, TC_ENDBLOCKDATA, TC_NULL
)
_JAVA_LONG_HEADER = bytes.fromhex(
    "aced0005"  # STREAM_MAGIC, STREAM_VERSION
    "7372000e6a6176612e6c616e672e4c6f6e67"  # TC_OBJECT, TC_CLASSDESC "java.lang.Long"
    "3b8be490cc8f23df"  # serialVersionUID
    "0200014a000576616c756578"  # SC_SERIALIZABLE, 1 поле: long value
    + _JAVA_NUMBER_SUPERCLASS
)
_JAVA_DOUBLE_HEADER = bytes.fromhex(
    "aced0005"  # STREAM_MAGIC, STREAM_VERSION
    "737200106a6176612e6c616e672e446f75626c65"  # TC_OBJECT, TC_CLASSDESC "...Double"
    "80b3c24a296bfb04"  # serialVersionUID
    "02000144000576616c756578"  # SC_SERIALIZABLE, 1 поле: double value
    + _JAVA_NUMBER_SUPERCLASS
)


class OperationResponse:
    # Константы кодов
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    # Режимы тела в строковом формате "code|mode|body"
    _BODY_STRING = 1
    _BODY_JAVA_OBJECT = 2
    _BODY_RESPONSE = 3

    # Предопределенные экземпляры (создаются после определения класса)
    ACCOUNT_MANAGER_RESPONSE: ClassVar["OperationResponse"]
    NO_USER_INCORRECT_PASSWORD_RESPONSE: ClassVar["OperationResponse"]
    UNDEFINED_ERROR_RESPONSE: ClassVar["OperationResponse"]
    NOT_LOGGED_RESPONSE: ClassVar["OperationResponse"]
    INCORRECT_SESSION_RESPONSE: ClassVar["OperationResponse"]
    SUCCEED_RESPONSE: ClassVar["OperationResponse"]
    NO_MONEY_RESPONSE: ClassVar["OperationResponse"]
    ENCODING_ERROR_RESPONSE: ClassVar["OperationResponse"]
    ALREADY_INITIATED_RESPONSE: ClassVar["OperationResponse"]
    NULL_ARGUMENT_EXCEPTION: ClassVar["OperationResponse"]
    CONNECTION_ERROR_RESPONSE: ClassVar["OperationResponse"]

    def __init__(self, code: int, body: Any = None) -> None:
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        result = str(self.code)
        if self.body is None:
            return result
        if isinstance(self.body, OperationResponse):
            return f"{result}|{self._BODY_RESPONSE}|{self.body.to_result_string()}"
        if isinstance(self.body, str):
            return f"{result}|{self._BODY_STRING}|{self.body}"
        body = self._response_to_string(self.body)
        return f"{result}|{self._BODY_JAVA_OBJECT}|{body}"

    @classmethod
    def from_string(cls, string: str) -> "OperationResponse":
        """Разбирает ответ сервера вида ``code`` или ``code|mode|body``.

        Некорректный ответ превращается в UNDEFINED_ERROR с исходной строкой.
        """
        try:
            return cls._parse(string)
        except (ValueError, RuntimeError):
            return OperationResponse(cls.UNDEFINED_ERROR, string)

    @classmethod
    def _parse(cls, string: str) -> "OperationResponse":
        code_text, has_body, rest = string.partition("|")
        code = int(code_text)
        if not has_body:
            if code < 0:
                raise ValueError(f"negative response code {code}")
            return OperationResponse(code, None)

        mode_text, has_mode, body = rest.partition("|")
        if not has_mode:
            raise ValueError(f"no body mode in response {string!r}")
        return OperationResponse(code, cls._decode_body(int(mode_text), body))

    @classmethod
    def _decode_body(cls, mode: int, body: str) -> Any:
        if mode == cls._BODY_STRING:
            return body
        if mode == cls._BODY_JAVA_OBJECT:
            return cls._response_from_string(body)
        if mode == cls._BODY_RESPONSE:
            return cls.from_string(body)
        raise ValueError(f"unknown body mode {mode}")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        sb = self.code_to_error_message(self.code)
        if self.body is not None:
            sb += f"[{str(self.body)}]"
        return sb

    @staticmethod
    def _response_to_string(obj: Any) -> str:
        """Сериализует число так же, как сервер: java.lang.Long или Double."""
        if isinstance(obj, bool) or not isinstance(obj, (int, float)):
            raise RuntimeError(
                f"Serialization error: unsupported body type {type(obj).__name__}"
            )
        try:
            if isinstance(obj, int):
                data = _JAVA_LONG_HEADER + struct.pack(">q", obj)
            else:
                data = _JAVA_DOUBLE_HEADER + struct.pack(">d", obj)
        except struct.error as e:
            raise RuntimeError(f"Serialization error: {e}") from e
        return base64.b64encode(data).decode("ascii")

    @staticmethod
    def _response_from_string(string: str) -> Any:
        try:
            data = base64.b64decode(string)
            file_like = BytesIO(data)
            java_obj = load(file_like)
            return java_obj.value
        except Exception as e:
            raise RuntimeError(f"Deserialization error: {e}") from e


# Инициализация статических экземпляров после определения класса
OperationResponse.ACCOUNT_MANAGER_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_LOGGED, None
)
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE = OperationResponse(
    OperationResponse.NO_USER_INCORRECT_PASSWORD, None
)
OperationResponse.UNDEFINED_ERROR_RESPONSE = OperationResponse(
    OperationResponse.UNDEFINED_ERROR, None
)
OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(
    OperationResponse.NOT_LOGGED, None
)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION, None
)
OperationResponse.SUCCEED_RESPONSE = OperationResponse(OperationResponse.SUCCEED, None)
OperationResponse.NO_MONEY_RESPONSE = OperationResponse(
    OperationResponse.NO_MONEY, None
)
OperationResponse.ENCODING_ERROR_RESPONSE = OperationResponse(
    OperationResponse.ENCODING_ERROR, None
)
OperationResponse.ALREADY_INITIATED_RESPONSE = OperationResponse(
    OperationResponse.ALREADY_INITIATED, None
)
OperationResponse.NULL_ARGUMENT_EXCEPTION = OperationResponse(
    OperationResponse.NULL_ARGUMENT, None
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR, None
)
