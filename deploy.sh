#!/bin/bash

# DeepCare Platform 배포 스크립트
# 사용법: ./deploy.sh [backup|restore|status|logs]

set -e

PROJECT_DIR="/home/$(whoami)/deepcare-platform"
COMPOSE_FILE="docker-compose-prod.yaml"
BACKUP_DIR="$PROJECT_DIR/backups"

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 로그 함수
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 디렉토리 확인
check_directory() {
    if [ ! -d "$PROJECT_DIR" ]; then
        log_error "프로젝트 디렉토리를 찾을 수 없습니다: $PROJECT_DIR"
        exit 1
    fi
    
    if [ ! -f "$PROJECT_DIR/$COMPOSE_FILE" ]; then
        log_error "Docker Compose 파일을 찾을 수 없습니다: $PROJECT_DIR/$COMPOSE_FILE"
        exit 1
    fi
    
    cd "$PROJECT_DIR"
}

# 백업 생성
create_backup() {
    log_info "백업 생성 중..."
    
    if [ ! -d "$BACKUP_DIR" ]; then
        mkdir -p "$BACKUP_DIR"
    fi
    
    BACKUP_FILE="$BACKUP_DIR/backup_$(date +%Y%m%d_%H%M%S).tar.gz"
    tar -czf "$BACKUP_FILE" \
        --exclude='backups' \
        --exclude='*.log' \
        --exclude='*.tmp' \
        .
    
    log_info "백업 완료: $BACKUP_FILE"
}

# 배포 실행
deploy() {
    log_info "배포 시작..."
    
    # 백업 생성
    create_backup
    
    # 기존 컨테이너 중지
    log_info "기존 컨테이너 중지 중..."
    docker-compose -f "$COMPOSE_FILE" down || true
    
    # 새로운 컨테이너 시작
    log_info "새로운 컨테이너 시작 중..."
    docker-compose -f "$COMPOSE_FILE" up -d
    
    # 헬스체크 대기
    log_info "서비스 준비 대기 중..."
    sleep 30
    
    # 상태 확인
    show_status
    show_logs
}

# 상태 확인
show_status() {
    log_info "서비스 상태:"
    docker-compose -f "$COMPOSE_FILE" ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"
}

# 로그 확인
show_logs() {
    log_info "최근 로그 (최근 20줄):"
    echo "=== App Logs ==="
    docker-compose -f "$COMPOSE_FILE" logs --tail=20 app
    echo ""
    echo "=== Nginx Logs ==="
    docker-compose -f "$COMPOSE_FILE" logs --tail=20 nginx
}

# 백업 복구
restore_backup() {
    if [ -z "$1" ]; then
        log_error "복구할 백업 파일을 지정해주세요."
        log_info "사용법: $0 restore <백업파일>"
        log_info "사용 가능한 백업:"
        ls -la "$BACKUP_DIR"/*.tar.gz 2>/dev/null || log_warn "백업 파일이 없습니다."
        exit 1
    fi
    
    BACKUP_FILE="$1"
    if [ ! -f "$BACKUP_FILE" ]; then
        log_error "백업 파일을 찾을 수 없습니다: $BACKUP_FILE"
        exit 1
    fi
    
    log_info "백업 복구 중: $BACKUP_FILE"
    
    # 현재 상태 백업
    create_backup
    
    # 컨테이너 중지
    docker-compose -f "$COMPOSE_FILE" down
    
    # 백업 복구
    tar -xzf "$BACKUP_FILE" --strip-components=0
    
    # 컨테이너 시작
    docker-compose -f "$COMPOSE_FILE" up -d
    
    log_info "백업 복구 완료"
    show_status
}

# 메인 함수
main() {
    case "${1:-deploy}" in
        "deploy")
            check_directory
            deploy
            ;;
        "backup")
            check_directory
            create_backup
            ;;
        "restore")
            check_directory
            restore_backup "$2"
            ;;
        "status")
            check_directory
            show_status
            ;;
        "logs")
            check_directory
            show_logs
            ;;
        "restart")
            check_directory
            log_info "서비스 재시작 중..."
            docker-compose -f "$COMPOSE_FILE" restart
            show_status
            ;;
        "stop")
            check_directory
            log_info "서비스 중지 중..."
            docker-compose -f "$COMPOSE_FILE" down
            ;;
        "start")
            check_directory
            log_info "서비스 시작 중..."
            docker-compose -f "$COMPOSE_FILE" up -d
            show_status
            ;;
        "help"|"-h"|"--help")
            echo "DeepCare Platform 배포 스크립트"
            echo ""
            echo "사용법: $0 [명령어]"
            echo ""
            echo "명령어:"
            echo "  deploy    - 배포 실행 (기본값)"
            echo "  backup    - 백업 생성"
            echo "  restore   - 백업 복구"
            echo "  status    - 서비스 상태 확인"
            echo "  logs      - 로그 확인"
            echo "  restart   - 서비스 재시작"
            echo "  stop      - 서비스 중지"
            echo "  start     - 서비스 시작"
            echo "  help      - 도움말 표시"
            ;;
        *)
            log_error "알 수 없는 명령어: $1"
            echo "도움말을 보려면: $0 help"
            exit 1
            ;;
    esac
}

# 스크립트 실행
main "$@" 