# DeepCare Platform 배포 가이드

## 사전 준비사항

### 1. 환경 변수 설정

배포 전에 다음 파일들을 생성하고 실제 값들을 입력하세요:

```bash
# 프로덕션 환경 변수 파일 생성
cp env.example .prod.env

# .prod.env 파일을 편집하여 실제 값들을 입력
# - 데이터베이스 비밀번호
# - OpenAI API 키
# - 기상청 API 키
# - 카카오 OAuth 설정 등
```

### 2. GitHub Secrets 설정

GitHub 저장소의 Settings > Secrets and variables > Actions에서 다음 시크릿을 설정해야 합니다:

#### 필수 시크릿:
- `HOST_IP`: `YOUR_SERVER_IP`
- `SERVER_USERNAME`: 서버의 사용자명 (예: `ubuntu`, `root`, `deepcare`)
- `SERVER_SSH_KEY`: 서버에 접속할 SSH 개인키 (전체 내용)

### 2. SSH 키 설정

#### 서버에서 SSH 키 생성:
```bash
ssh-keygen -t rsa -b 4096 -C "github-actions@deployment"
```

#### 공개키를 서버의 authorized_keys에 추가:
```bash
cat ~/.ssh/id_rsa.pub >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

#### GitHub Secrets에 개인키 추가:
- `SERVER_SSH_KEY`에 `~/.ssh/id_rsa` 파일의 전체 내용을 복사하여 붙여넣기

### 3. 서버 준비사항

#### Docker 및 Docker Compose 설치:
```bash
# Docker 설치
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Docker Compose 설치
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 재로그인 또는 새 터미널 세션 시작
```

#### 프로젝트 디렉토리 생성:
```bash
mkdir -p ~/deepcare-platform
cd ~/deepcare-platform
```

### 4. 배포 프로세스

1. **자동 배포**: `main` 또는 `master` 브랜치에 푸시하면 자동으로 배포됩니다.
2. **수동 배포**: GitHub Actions 탭에서 "Deploy to Production Server" 워크플로우를 수동으로 실행할 수 있습니다.

### 5. 배포 후 확인사항

#### 서비스 상태 확인:
```bash
cd ~/deepcare-platform
docker-compose -f docker-compose-prod.yaml ps
```

#### 로그 확인:
```bash
# 전체 로그
docker-compose -f docker-compose-prod.yaml logs

# 특정 서비스 로그
docker-compose -f docker-compose-prod.yaml logs app
docker-compose -f docker-compose-prod.yaml logs nginx
```

#### 포트 확인:
```bash
# 열린 포트 확인
sudo netstat -tlnp | grep -E ':(80|443|8080|5432|8086|9092|9093|9094)'
```

### 6. 문제 해결

#### 컨테이너가 시작되지 않는 경우:
```bash
# 로그 확인
docker-compose -f docker-compose-prod.yaml logs

# 컨테이너 재시작
docker-compose -f docker-compose-prod.yaml restart

# 전체 재배포
docker-compose -f docker-compose-prod.yaml down
docker-compose -f docker-compose-prod.yaml up -d
```

#### SSL 인증서 문제:
```bash
# Certbot 컨테이너 재시작
docker-compose -f docker-compose-prod.yaml restart certbot

# 수동으로 인증서 갱신
docker-compose -f docker-compose-prod.yaml exec certbot certbot renew
```

### 7. 백업 및 복구

#### 백업:
```bash
cd ~/deepcare-platform
cp docker-compose-prod.yaml docker-compose-prod.yaml.backup.$(date +%Y%m%d_%H%M%S)
```

#### 복구:
```bash
cd ~/deepcare-platform
cp docker-compose-prod.yaml.backup.YYYYMMDD_HHMMSS docker-compose-prod.yaml
docker-compose -f docker-compose-prod.yaml up -d
```

### 8. 모니터링

#### 시스템 리소스 모니터링:
```bash
# Docker 컨테이너 리소스 사용량
docker stats

# 시스템 리소스
htop
df -h
free -h
```

#### 로그 모니터링:
```bash
# 실시간 로그 모니터링
docker-compose -f docker-compose-prod.yaml logs -f
``` 