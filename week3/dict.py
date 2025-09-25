# IT 용어와 설명을 담은 딕셔너리
it_dictionary = {
    "AI": "AI - 인공지능 (Artificial Intelligence)",
    "ML": "ML - 머신러닝 (Machine Learning)",
    "DL": "DL - 딥러닝 (Deep Learning)",
    "Big Data": "Big Data - 빅 데이터",
    "Cloud": "Cloud - 클라우드 컴퓨팅",
    "IoT": "IoT - 사물 인터넷 (Internet of Things)",
    "Blockchain": "Blockchain - 블록체인",
    "API": "API - 응용 프로그래밍 인터페이스 (Application Programming Interface)",
    "UI": "UI - 사용자 인터페이스 (User Interface)",
    "UX": "UX - 사용자 경험 (User Experience)",
    "AR": "AR - 증강 현실 (Augmented Reality)",
    "VR": "VR - 가상 현실 (Virtual Reality)",
    "DevOps": "DevOps - 데브옵스 (Development and Operations)",
    "Agile": "Agile - 애자일 개발 방법론",
    "Serverless": "Serverless - 서버리스 컴퓨팅",
    "Container": "Container - 컨테이너 기술 (Docker 등)",
    "Microservice": "Microservice - 마이크로서비스 아키텍처",
    "Cybersecurity": "Cybersecurity - 사이버 보안",
    "Data Science": "Data Science - 데이터 과학",
    "Data Mining": "Data Mining - 데이터 마이닝"
}

# 용어에 대한 설명을 찾는 함수
def get_definition(term):
    """
    IT 용어에 대한 정의를 반환합니다.
    :param term: IT 용어
    :return: 용어에 대한 설명, 없으면 "정의를 찾을 수 없습니다." 반환
    """
    if term in it_dictionary:
        return it_dictionary[term]
    else:
        return "정의를 찾을 수 없습니다."

# 메인 실행 블록
if __name__ == "__main__":
    while True:
        term = input("IT 용어를 입력하세요 (종료하려면 '종료' 입력): ")  # 사용자로부터 IT 용어 입력 받기
        if term == "종료":
            break  # '종료' 입력 시 반복문 종료
        definition = get_definition(term)
        print(f"{term}: {definition}")
    print("프로그램을 종료합니다.")