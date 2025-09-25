import streamlit as st

def add(x, y):
    """더하기 함수"""
    return x + y

def subtract(x, y):
    """빼기 함수"""
    return x - y

def multiply(x, y):
    """곱하기 함수"""
    return x * y

def divide(x, y):
    """나누기 함수"""
    if y == 0:
        return "0으로 나눌 수 없습니다."
    return x / y

# 계산기 사용 예시
st.title("간단한 계산기")

num1 = st.number_input("첫 번째 숫자를 입력하세요:", value=0.0)
num2 = st.number_input("두 번째 숫자를 입력하세요:", value=0.0)

operation = st.selectbox(
    "연산을 선택하세요:",
    ("더하기", "빼기", "곱하기", "나누기")
)

if operation == "더하기": result = add(num1, num2)
elif operation == "빼기": result = subtract(num1, num2)
elif operation == "곱하기": result = multiply(num1, num2)
elif operation == "나누기": result = divide(num1, num2)
else: result = "잘못된 입력"

st.write("결과:", result)