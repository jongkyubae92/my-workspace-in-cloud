# 클라우드 자원 점검 및 정리 체크리스트

- 리전 : 아시아 태평양(서울) ap-northeast-2
- 정리 후 다시 조회한 시각 : 2026-12-23 01:12:47 (한국 시각)

## 1. 자원 목록

| 자원 | 생성 구분 | 식별자 | 생성 시각 | 과금 시작 시점 | 정리 후 조회 결과 |
| --- | --- | --- | --- | --- | --- |
| EC2 인스턴스 | 직접 생성 | `i-0c5b9c38788273a4e` | 2026-12-23 00:54:26 | 인스턴스가 실행 중(`running`) 상태가 된 때 | 인스턴스가 종료됨(`terminated`) |
| 키페어 | 직접 생성 | `key-0df2f5eef78381d08` (`practice-key`) | 2026-12-23 00:51:47 | 해당 없음 (무료) | 키페어 0개 |
| EBS 볼륨 | **동반 생성** | `vol-09c849c7f6136ee8f` | 2026-12-23 00:54:26 | 볼륨이 만들어진 때 | 볼륨 0개 (인스턴스 종료와 함께 삭제됨) |
| 보안 그룹 | 직접 생성 | `sg-02bbf26f7a6b61d12` (`practice-sg`) | 해당 없음 | 해당 없음 (무료) | 목록에 없음 (기본 보안 그룹 `default`만 남음) |
| 공인 IPv4 주소 | **동반 생성** | 13.209.8.151 (껐다가 다시 켠 뒤의 주소) | 해당 없음 | 인스턴스에 주소가 할당된 때 | 인스턴스가 종료되어 반환됨 (`PublicIP: null`) |

생성 시각은 한국 시각(UTC+9)입니다.

### 직접 생성과 동반 생성 구분

- **직접 생성** : 내가 이름이나 설정을 정해 새로 만든 자원
- **동반 생성** : 인스턴스를 만들 때 AWS가 함께 만들거나 할당한 자원

| 자원 | 생성 구분 | 만들어진 과정 | 정리 방법 |
| --- | --- | --- | --- |
| EC2 인스턴스 | 직접 생성 | 인스턴스 시작 화면에서 유형과 운영체제를 골라 생성 | 직접 종료 (`terminate-instances`) |
| 키페어 | 직접 생성 | 인스턴스 시작 화면에서 `practice-key`라는 이름으로 새로 생성 | 직접 삭제 (`delete-key-pair`) |
| 보안 그룹 | 직접 생성 | 인스턴스 시작 화면에서 `practice-sg`라는 이름으로 새로 생성 | 직접 삭제 (`delete-security-group`) |
| EBS 볼륨 | **동반 생성** | 인스턴스의 기본 디스크(8GiB)로 함께 생성 | 인스턴스 종료와 함께 자동 삭제 (`DeleteOnTermination: true`) |
| 공인 IPv4 주소 | **동반 생성** | 인스턴스가 켜질 때 자동으로 할당 | 인스턴스 종료와 함께 자동 반환 |

직접 생성한 키페어와 보안 그룹은 인스턴스를 종료해도 남기 때문에 따로 삭제했습니다.

추가로 생성한 자원 : EC2 관련 자원은 없음. 탄력적 IP 주소도 0개입니다.

## 2. 정리 후 다시 조회한 출력

### ⑴ 자원 삭제

```console
$ aws ec2 terminate-instances --instance-ids i-0c5b9c38788273a4e --output json --no-cli-pager
{
    "TerminatingInstances": [
        {
            "InstanceId": "i-0c5b9c38788273a4e",
            "CurrentState": {
                "Code": 32,
                "Name": "shutting-down"
            },
            "PreviousState": {
                "Code": 16,
                "Name": "running"
            }
        }
    ]
}
$ aws ec2 wait instance-terminated --instance-ids i-0c5b9c38788273a4e
$ aws ec2 delete-security-group --group-id sg-02bbf26f7a6b61d12 --output json --no-cli-pager
{
    "Return": true,
    "GroupId": "sg-02bbf26f7a6b61d12"
}
$ aws ec2 delete-key-pair --key-name practice-key --output json --no-cli-pager
{
    "Return": true,
    "KeyPairId": "key-0df2f5eef78381d08"
}
```

### ⑵ 다시 조회

```console
$ aws ec2 describe-instances --instance-ids i-0c5b9c38788273a4e --query 'Reservations[].Instances[].{ID:InstanceId,State:State.Name,PublicIP:PublicIpAddress}' --output json --no-cli-pager
[
    {
        "ID": "i-0c5b9c38788273a4e",
        "State": "terminated",
        "PublicIP": null
    }
]
$ aws ec2 describe-volumes --query 'Volumes[].VolumeId' --output json --no-cli-pager
[]
$ aws ec2 describe-key-pairs --query 'KeyPairs[].KeyName' --output json --no-cli-pager
[]
$ aws ec2 describe-security-groups --query 'SecurityGroups[].GroupName' --output json --no-cli-pager
[
    "default"
]
$ aws ec2 describe-addresses --query 'Addresses[].PublicIp' --output json --no-cli-pager
[]
$ date
Tue Dec 22 04:12:47 PM UTC 2026
```

내 컴퓨터에 저장한 키 파일 삭제 확인 (사용자 이름은 `<사용자>`로 가림):

```console
PS> icacls "$HOME\.ssh\practice-key.pem" /grant:r "${env:USERNAME}:F"
처리된 파일: C:\Users\<사용자>\.ssh\practice-key.pem
1 파일을 처리했으며 0 파일은 처리하지 못했습니다.
PS> Remove-Item -Force "$HOME\.ssh\practice-key.pem"
PS> Test-Path "$HOME\.ssh\practice-key.pem"
False
```

## 3. CloudTrail 이벤트 기록

| 이벤트 | 시각 | 사용자 | 인스턴스 ID |
| --- | --- | --- | --- |
| RunInstances | 2026-12-23 00:54:26 | `practice-user` | `i-0c5b9c38788273a4e` |
| TerminateInstances | 2026-12-23 01:10:36 | `practice-user` | `i-0c5b9c38788273a4e` |

표의 시각은 한국 시각이고, 아래 출력의 시각은 UTC입니다.

```console
$ aws cloudtrail lookup-events --lookup-attributes AttributeKey=ResourceName,AttributeValue=i-0c5b9c38788273a4e --query "Events[?EventName=='RunInstances'||EventName=='TerminateInstances'].{Time:EventTime,Event:EventName,User:Username,Instance:Resources[?ResourceType=='AWS::EC2::Instance'].ResourceName|[0]}" --output json --no-cli-pager
[
    {
        "Time": "2026-12-22T16:10:36+00:00",
        "Event": "TerminateInstances",
        "User": "practice-user",
        "Instance": "i-0c5b9c38788273a4e"
    },
    {
        "Time": "2026-12-22T15:54:26+00:00",
        "Event": "RunInstances",
        "User": "practice-user",
        "Instance": "i-0c5b9c38788273a4e"
    }
]
```

## 4. 자원별 과금 설명

자원마다 비용이 언제부터 발생하고 언제 멈추는지, 이번 실습에서 비용이 얼마나 발생했는지 기록했습니다.

- EC2 인스턴스 : 인스턴스가 켜져서 실행 중(`running`) 상태가 되면 요금이 초 단위로 계산되고, 중지하거나 종료하면 멈춥니다. 서울 리전의 t3.micro(Linux)는 시간당 $0.013입니다.
- EBS 볼륨 : 볼륨을 만든 때부터 삭제할 때까지 요금이 발생합니다. 인스턴스를 중지해도 볼륨은 남아 있어서 요금이 계속 발생합니다. gp3는 1GB당 한 달에 $0.0912이고, 8GiB이면 한 달에 약 $0.73입니다.
- 공인 IPv4 주소 : 주소가 할당된 동안 시간당 $0.005가 발생합니다. 자동으로 받은 주소는 인스턴스를 중지하거나 종료하면 반환되어 요금 계산도 중단됩니다.
- 키페어와 보안 그룹 : 무료로 제공되므로 비용이 발생하지 않습니다. 하지만 남겨 두면 쓰지 않는 접속 수단이 되므로 삭제했습니다.
- 이번 실습의 비용 발생 여부 : 유료 플랜이므로 비용은 발생합니다. 인스턴스를 만들고 종료할 때까지 약 16분이 걸렸고, 위 단가로 계산하면 $0.01보다 적습니다. 가입할 때 받은 크레딧 US$100에서 먼저 차감될 것으로 예상합니다. 실제 청구 금액은 아직 확인하지 못했습니다.

단가 출처 : [EC2 요금](https://aws.amazon.com/ec2/pricing/on-demand/), [EBS 요금](https://aws.amazon.com/ebs/pricing/), [공인 IPv4 요금](https://aws.amazon.com/vpc/pricing/) (2026-12-23 확인, 세금 제외)
