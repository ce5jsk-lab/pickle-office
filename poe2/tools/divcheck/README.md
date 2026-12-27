# 화폐거래소 호가 읽기 도구

단축키를 누른 순간 화면을 1회 캡처해 가운데 시장 비율 목록에서 비율과 재고를 읽고 오버레이 창에 표시한다. 자동 반복 캡처와 게임 입력은 넣지 않는다.

## 받기

PC에 git이 없으면 저장소에서 이 폴더를 압축 파일(zip)로 받아 압축을 푼다. GitHub 저장소 페이지의 Code 버튼에서 Download ZIP을 누르면 전체를 받을 수 있고, 그 안에서 poe2/tools/divcheck 폴더만 쓰면 된다.

## 설치

```
pip install mss pynput winrt-Windows.Media.Ocr winrt-Windows.Globalization winrt-Windows.Graphics.Imaging winrt-Windows.Storage.Streams
```

Windows OCR 한국어 언어 팩이 필요하다. 설정 > 시간 및 언어 > 언어에서 한국어 OCR 기능이 설치돼 있어야 한다.

Windows OCR이 안 되면 대체로 Tesseract를 쓴다.

```
pip install pytesseract pillow
```

Tesseract 본체와 한국어 데이터(kor.traineddata)를 따로 설치해야 한다.

## 실행

```
python divcheck.py
```

게임에서 화폐거래소 시장 비율 목록을 가운데 펼친 뒤 F9를 누른다. 결과는 항상 위에 뜨는 오버레이 창에 버전과 함께 표시된다. 종료는 F10 또는 창의 종료 버튼이다.

기준 화면은 1776x999, 요청 아이템 왼쪽, 보유 아이템 오른쪽, 비율과 재고는 가운데 팝업이다. 재고는 거래 단위 수로 계산하고, 최대 요청 수량은 재고 × 단위 앞 숫자로 표시한다. 비율 방향은 요청·보유 라벨로 확정한다.

## 조정 필요

- 캡처 영역 좌표(REGION)는 실제 화면으로 조정해야 한다.
- 전체화면 독점 모드에서는 캡처가 검게 나올 수 있다. 테두리 없는 창 모드에서 테스트한다.
