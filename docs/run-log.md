# 클라우드 인스턴스 및 AI API 실행 기록

- 실습 날짜 : 2026-12-23
- 리전 : 아시아 태평양(서울) ap-northeast-2
- 요금 플랜과 예상 비용 : 유료 플랜, 업그레이드 전에 확인한 크레딧 US$100.00, 3시간 사용 시 약 US$0.06 예상(세금 제외)
- 예산 알림 : 월별 비용 예산 `practice-budget`, 금액 US$1.00 (실제 지출 85%와 100%, 예상 지출 100%에서 이메일 알림)
- 루트 사용자 MFA 설정 : 패스키(생체인증)로 등록, IAM 대시보드에서 "루트 사용자에게 MFA 있음" 확인

## 1. 실습용 IAM 사용자 접속

- IAM 사용자 이름 : `practice-user`
- 부여한 정책 : `AmazonEC2FullAccess`, `AWSCloudShellFullAccess`, `AWSCloudTrail_ReadOnlyAccess`

콘솔 화면에 표시된 글자:

```text
계정 메뉴
  계정 ID: 9481-2447-3100
  practice-user
리전 선택
  아시아 태평양(서울)
```

CloudShell에서 확인한 계정 번호와 사용자 ARN:

```console
$ aws sts get-caller-identity
{
    "UserId": "AIDA5ZQE7K4GNTLAHK2Q6",
    "Account": "948124473100",
    "Arn": "arn:aws:iam::948124473100:user/practice-user"
}
```

## 2. 인스턴스 생성과 키 접속

| 항목 | 값 |
| --- | --- |
| 인스턴스 ID | `i-0c5b9c38788273a4e` |
| 인스턴스 유형 | t3.micro |
| 운영체제 | Ubuntu Server 26.04 LTS, 64비트(x86) |
| 인스턴스 생성 시각 | 2026-12-23 00:54:26 (한국 시각) |
| 키페어 이름 | `practice-key` |
| 키페어 보관 위치 | 내 컴퓨터의 사용자 홈 폴더 아래 `.ssh\practice-key.pem` (저장소 밖) |
| 키페어 생성 시각 | 2026-12-23 00:51:47 (한국 시각) |

명령 출력의 시각은 UTC(`+00:00`)이며, 표에는 9시간을 더한 한국 시각으로 적었습니다.

### ⑴ 생성한 인스턴스 조회 (CloudShell)

```console
$ aws ec2 describe-instances --instance-ids $ID --query 'Reservations[].Instances[].{ID:InstanceId,Type:InstanceType,Launch:LaunchTime,State:State.Name,PublicIP:PublicIpAddress,SG:SecurityGroups[].GroupId}' --output json --no-cli-pager
[
    {
        "ID": "i-0c5b9c38788273a4e",
        "Type": "t3.micro",
        "Launch": "2026-12-22T15:54:26+00:00",
        "State": "running",
        "PublicIP": "3.39.191.55",
        "SG": [
            "sg-02bbf26f7a6b61d12"
        ]
    }
]
$ aws ec2 describe-volumes --filters Name=attachment.instance-id,Values=$ID --query 'Volumes[].{ID:VolumeId,Size:Size,Created:CreateTime,DeleteOnTermination:Attachments[0].DeleteOnTermination}' --output json --no-cli-pager
[
    {
        "ID": "vol-09c849c7f6136ee8f",
        "Size": 8,
        "Created": "2026-12-22T15:54:26.830000+00:00",
        "DeleteOnTermination": true
    }
]
$ aws ec2 describe-key-pairs --key-names practice-key --query 'KeyPairs[].{Name:KeyName,ID:KeyPairId,Created:CreateTime}' --output json --no-cli-pager
[
    {
        "Name": "practice-key",
        "ID": "key-0df2f5eef78381d08",
        "Created": "2026-12-22T15:51:47.057000+00:00"
    }
]
```

### ⑵ 보안 그룹의 SSH 22/tcp 허용 출처 (CloudShell)

```console
$ aws ec2 describe-security-groups --filters Name=group-name,Values=practice-sg --query 'SecurityGroups[].{ID:GroupId,Name:GroupName,Inbound:IpPermissions[].{Port:FromPort,Proto:IpProtocol,Source:IpRanges[].CidrIp}}' --output json --no-cli-pager
[
    {
        "ID": "sg-02bbf26f7a6b61d12",
        "Name": "practice-sg",
        "Inbound": [
            {
                "Port": 22,
                "Proto": "tcp",
                "Source": [
                    "14.5.x.x/32"
                ]
            }
        ]
    }
]
```

허용 출처는 내 공인 IP 주소 하나(`/32`)입니다. 개인 정보이므로 뒤의 두 자리를 `x`로 가렸습니다.

### ⑶ 접속 전 키 파일 권한 (내 컴퓨터)

```console
PS> icacls "$HOME\.ssh\practice-key.pem" /inheritance:r /grant:r "${env:USERNAME}:R"
처리된 파일: C:\Users\<사용자>\.ssh\practice-key.pem
1 파일을 처리했으며 0 파일은 처리하지 못했습니다.
PS> icacls "$HOME\.ssh\practice-key.pem"
C:\Users\<사용자>\.ssh\practice-key.pem <컴퓨터 이름>\<사용자>:(R)

1 파일을 처리했으며 0 파일은 처리하지 못했습니다.
```

Windows에서는 `ls -l` 대신 `icacls`로 확인했습니다. 내 계정의 읽기 권한 `(R)` 하나만 남아 있어 `-r--------`와 같은 상태입니다. 컴퓨터 이름과 사용자 이름은 `<컴퓨터 이름>`, `<사용자>`로 가렸습니다.

### ⑷ SSH 접속과 접속 확인

```console
PS> scp -i "$HOME\.ssh\practice-key.pem" call_once.py ubuntu@3.39.191.55:~
The authenticity of host '3.39.191.55 (3.39.191.55)' can't be established.
ED25519 key fingerprint is SHA256:9JAtI9WXBqLtdaBLMUoTiaoQj5qD7wtHmJxamPEpTcw.
This key is not known by any other names.
Are you sure you want to continue connecting (yes/no/[fingerprint])?
Warning: Permanently added '3.39.191.55' (ED25519) to the list of known hosts.
call_once.py                100% 1689   206.2KB/s   00:00
PS> ssh -i "$HOME\.ssh\practice-key.pem" ubuntu@3.39.191.55
Welcome to Ubuntu 26.04.1 LTS (GNU/Linux 7.0.0-1021-aws x86_64)
(접속 안내문 중략)
ubuntu@ip-172-31-45-198:~$ hostname; whoami; python3 --version
ip-172-31-45-198
ubuntu
Python 3.14.4
```

## 3. 인스턴스 내부 웹 서버 응답

### ⑴ 설치와 페이지 구성

```console
$ sudo apt-get update && sudo apt-get install -y nginx
(패키지 목록과 내려받기 출력 중략)
Setting up nginx-common (1.28.3-2ubuntu1.16) ...
Created symlink '/etc/systemd/system/multi-user.target.wants/nginx.service' → '/usr/lib/systemd/system/nginx.service'.
Setting up nginx (1.28.3-2ubuntu1.16) ...
$ echo '<h1>practice server</h1>' | sudo tee /var/www/html/index.html
<h1>practice server</h1>
```

Ubuntu에서는 설치가 끝나면 Nginx가 자동으로 실행됩니다.

### ⑵ HTTP 응답

```console
$ curl -I http://localhost
HTTP/1.1 200 OK
Server: nginx/1.28.3 (Ubuntu)
Date: Tue, 22 Dec 2026 15:58:31 GMT
Content-Type: text/html
Content-Length: 25
Last-Modified: Tue, 22 Dec 2026 15:58:28 GMT
Connection: keep-alive
ETag: "6b2a9e24-19"
Accept-Ranges: bytes
```

## 4. AI API 호출과 키 관리

- 선택한 서비스와 모델 : Google Gemini API 무료 등급, `gemini-3.5-flash-lite`
- 확인한 데이터 사용 정책 : 무료 등급에서는 제가 입력한 내용과 응답을 Google과 다른 사람이 검토할 수도 있으며, 제품을 개선하는 데 쓰일 수도 있습니다. 이러한 점을 고려하여 저는 개인정보를 포함하지 않은 짧은 종류의 문장 위주로 사용했습니다. ([Gemini API 약관](https://ai.google.dev/gemini-api/terms)의 Unpaid Services 항목)

### ⑴ 환경변수 설정 (키 값 제외)

```console
$ read -rsp 'KEY: ' AI_API_KEY && export AI_API_KEY && echo OK
KEY: OK
```

`read -s`를 사용해 입력한 키가 화면에 표시되지 않습니다.

- 이 방법을 선택한 이유 : 키를 파일이나 명령어에 적는다면, 키의 일부가 디스크에 남아 유출될 위험이 있습니다. `read`로 입력하면 접속해 있는 동안에만 키가 메모리에 있고, 접속을 종료하면 키는 그 즉시 메모리에서 사라집니다. 한 번만 호출하는 실습이므로 접속할 때마다 다시 입력하는 불편보다 보안과 안전이 더 중요하다고 판단했습니다.
- 키 값이 저장될 수 있는 위치 : 셸 기록 파일(`~/.bash_history`), `~/.bashrc`나 `.env` 같은 설정 파일, 소스 코드, 터미널 화면에 남을 수 있습니다. 실제로 저는 이번 실습에서 입력 실수로 화면과 셸 기록에 키가 남아 키를 새로 발급받았습니다.

### ⑵ 요청 1건과 응답 원문

```console
$ python3 call_once.py
[모델] gemini-3.5-flash-lite
[요청] 한 문장으로 자기소개를 써 주세요
[상태 코드] 200
[응답 본문]
{
  "candidates": [
    {
      "content": {
        "parts": [
          {
            "text": "끊임없이 배우고 성장하며 가치를 만들어내는 개발자(또는 기획자/마케터 등 직무) [이름]입니다.",
            "thoughtSignature": "EqMBCqABAVjVB3s/FNl5n2J9+abkGqXsKg0Dr6HV1bbbg8ssr1KTPI4PcEWSQxUdbvFC+pPLLRg7ZHaw2AW5HHQZonA9yl1zKyLmUngBGFEfuaZVH/qCMf6Ym6bgCEqTTahKIDwz1udwVzbiYDixRf80Yw+T4D7/7/S1BoNxaEAOqUnBt5VIjOoP/WXHUY71ZplgOA1xQp86pBaq+j0cSnKsKVv6xQ=="
          }
        ],
        "role": "model"
      },
      "finishReason": "STOP",
      "index": 0
    }
  ],
  "usageMetadata": {
    "promptTokenCount": 9,
    "candidatesTokenCount": 33,
    "totalTokenCount": 42,
    "promptTokensDetails": [
      {
        "modality": "TEXT",
        "tokenCount": 9
      }
    ],
    "serviceTier": "standard"
  },
  "modelVersion": "gemini-3.5-flash-lite",
  "responseId": "7J8qa720B_3Bvr0P69iYwQg"
}
```

- 응답에서 확인한 모델 이름과 사용량 : `gemini-3.5-flash-lite`, 요청 9토큰 + 응답 33토큰 = 총 42토큰

### ⑶ 남은 키 값 확인과 제거

실습 중 셸 기록에 키가 한 번 남아 제거했습니다. 과정은 [오류 및 조치 기록](troubleshooting.md)에 적었습니다. 새 키를 넣은 뒤에는 키 값이 들어 있는 파일이 있는지 검색했습니다.

```console
$ history -a; printenv AI_API_KEY | sudo grep -rlF -f - /home /etc /var/www /tmp; echo "result: ${PIPESTATUS[1]}"
result: 1
```

`result: 1`은 `grep`이 일치하는 파일을 찾지 못했다는 뜻이므로 파일에 남은 키가 없습니다. 환경변수의 키는 접속이 끊기면서 사라졌고, 다시 접속해 0건인 것을 5번 항목에서 확인했습니다.

## 5. (보너스) 인스턴스를 껐다가 다시 켠 결과

끄기 전:

```console
$ echo disk > ~/on-disk.txt; echo memory > /dev/shm/in-memory.txt
$ hostname -I; ls ~/on-disk.txt /var/www/html/index.html /dev/shm/in-memory.txt; printenv | grep -c AI_API_KEY; systemctl is-active nginx; uptime -s
172.31.45.198
/dev/shm/in-memory.txt  /home/ubuntu/on-disk.txt  /var/www/html/index.html
1
active
2026-12-22 15:54:30
```

다시 켠 뒤:

```console
$ hostname -I; ls ~/on-disk.txt /var/www/html/index.html /dev/shm/in-memory.txt; printenv | grep -c AI_API_KEY; systemctl is-active nginx; uptime -s
172.31.45.198
ls: cannot access '/dev/shm/in-memory.txt': No such file or directory
/home/ubuntu/on-disk.txt  /var/www/html/index.html
0
active
2026-12-22 16:08:38
```

| 항목 | 끄기 전 | 다시 켠 뒤 | 결과 (남음 / 사라짐 / 바뀜) |
| --- | --- | --- | --- |
| 인스턴스 ID | `i-0c5b9c38788273a4e` | 같음 | 남음 |
| 사설 IPv4 주소 | 172.31.45.198 | 172.31.45.198 | 남음 |
| 공인 IPv4 주소 | 3.39.191.55 | 새 주소 (체크리스트에 기재) | 바뀜 |
| 홈 디렉터리의 파일 (EBS) | 있음 | 있음 | 남음 |
| 웹 페이지 파일 (EBS) | 있음 | 있음 | 남음 |
| 메모리에 둔 파일 (`/dev/shm`) | 있음 | 없음 | 사라짐 |
| 환경변수 `AI_API_KEY` | 1건 | 0건 | 사라짐 |
| 웹 서버 실행 상태 | active | active | 부팅할 때 자동으로 다시 실행됨 |
| 부팅 시각 | 2026-12-22 15:54:30 (UTC) | 2026-12-22 16:08:38 (UTC) | 바뀜 |

서버를 오래 켜 두게 될 때 먼저 확인할 것:

가장 먼저 비용을 확인합니다. 서버를 꺼 두어도 디스크(EBS) 요금은 계속 발생하므로 예산 알림이 켜져 있는지 확인합니다. 다음으로 SSH 허용 출처가 내 IP로 제한되어 있는지, 보안 업데이트가 밀려 있지 않은지 확인합니다. 마지막으로, 서버를 껐다 켜도 문제가 없는지 확인합니다. 이번 실습에서 공인 IP 주소가 바뀌고 메모리에 둔 파일과 환경변수가 사라졌기 때문에, 중요한 데이터는 따로 디스크에 저장해 두어야 합니다.
