# GitHub Actions EC2 Deployment Setup

This document explains how to set up automated deployment of your Research Agent application to AWS EC2 using GitHub Actions and Docker.

##  Quick Setup Overview

The GitHub Action workflow will:
1. **Build & Test** - Validate your code and build Docker image
2. **Push to Registry** - Upload to Docker Hub for deployment
3. **Deploy to EC2** - Automatically deploy to your EC2 instance
4. **Health Check** - Verify the deployment was successful

## 📋 Prerequisites

### 1. EC2 Instance Setup
Your EC2 instance needs:
- **Docker** and **Docker Compose** installed
- **SSH access** configured
- **Security groups** allowing HTTP (80) and HTTPS (443)
- **Sufficient resources** (recommended: t3.medium or larger)

#### Install Docker on EC2 (Amazon Linux 2):
```bash
sudo yum update -y
sudo yum install -y docker
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -a -G docker ec2-user

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. Docker Hub Account
- Create account at [hub.docker.com](https://hub.docker.com)
- Create repository: `your-username/research-agent`

### 3. Domain Setup (Optional)
- Point your domain to EC2 public IP
- Caddy will automatically handle SSL certificates

##  GitHub Secrets Configuration

Go to your GitHub repository → **Settings** → **Secrets and variables** → **Actions**

Add these repository secrets:

### Required Secrets

| Secret Name | Description | Example |
|-------------|-------------|---------|
| `DOCKER_USERNAME` | Your Docker Hub username | `yourusername` |
| `DOCKER_PASSWORD` | Docker Hub access token | `dckr_pat_...` |
| `EC2_HOST` | EC2 instance public IP or domain | `3.84.123.45` |
| `EC2_USERNAME` | SSH username | `ec2-user` |
| `EC2_PRIVATE_KEY` | SSH private key content | `-----BEGIN OPENSSH PRIVATE KEY-----...` |

### Application Secrets

| Secret Name | Description | Required |
|-------------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API key |  Yes |
| `ANTHROPIC_API_KEY` | Anthropic Claude API key |  Yes |
| `WINSTON_API_KEY` | Winston AI detection key |  Optional |
| `COPYSCAPE_USERNAME` | Copyscape username |  Optional |
| `COPYSCAPE_API_KEY` | Copyscape API key |  Optional |

### Optional Secrets

| Secret Name | Description | Default |
|-------------|-------------|---------|
| `DOMAIN_NAME` | Your custom domain | Uses EC2 IP |
| `EC2_PORT` | SSH port | `22` |

## 🛠️ Setup Steps

### Step 1: Create Docker Hub Access Token
1. Go to [Docker Hub Security Settings](https://hub.docker.com/settings/security)
2. Click **"New Access Token"**
3. Name: `github-actions-research-agent`
4. Permissions: **Read, Write, Delete**
5. Copy the token to `DOCKER_PASSWORD` secret

### Step 2: Generate SSH Key for EC2 Access
```bash
# Generate new SSH key pair
ssh-keygen -t rsa -b 4096 -f ~/.ssh/research-agent-deploy

# Copy public key to EC2
ssh-copy-id -i ~/.ssh/research-agent-deploy.pub ec2-user@YOUR_EC2_IP

# Copy private key content to GitHub secret
cat ~/.ssh/research-agent-deploy
```

### Step 3: Configure EC2 Security Groups
Ensure your EC2 security group allows:
- **SSH (22)** - From GitHub Actions IP ranges
- **HTTP (80)** - From anywhere (0.0.0.0/0)
- **HTTPS (443)** - From anywhere (0.0.0.0/0)

### Step 4: Test SSH Connection
```bash
ssh -i ~/.ssh/research-agent-deploy ec2-user@YOUR_EC2_IP
```

##  Deployment Process

### Automatic Deployment
The workflow triggers automatically on:
- **Push to main/master** - Full deployment
- **Pull requests** - Build and test only
- **Manual trigger** - Via GitHub Actions tab

### Manual Deployment
1. Go to **Actions** tab in your repository
2. Select **"Deploy Research Agent to EC2"**
3. Click **"Run workflow"**
4. Choose branch and click **"Run workflow"**

##  Monitoring & Troubleshooting

### Check Deployment Status
```bash
# SSH into EC2
ssh ec2-user@YOUR_EC2_IP

# Check running containers
cd ~/research-agent
docker-compose ps

# View application logs
docker-compose logs -f research-agent

# View Caddy logs
docker-compose logs -f caddy
```

### Common Issues

#### 1. Build Failures
- Check if all dependencies are in `requirements.txt`
- Ensure `validate.py` script exists and runs successfully

#### 2. Docker Push Failures
- Verify Docker Hub credentials
- Check repository name matches `DOCKER_USERNAME/research-agent`

#### 3. SSH Connection Issues
- Verify EC2 security groups allow SSH from GitHub Actions
- Ensure private key format is correct (including headers/footers)
- Check EC2 instance is running and accessible

#### 4. Application Not Starting
- Check environment variables are set correctly
- Verify API keys are valid
- Review container logs for specific errors

### GitHub Actions Logs
View detailed logs in:
1. Repository → **Actions** tab
2. Click on workflow run
3. Expand job steps to see detailed output

##  Accessing Your Application

After successful deployment:
- **With domain**: `https://yourdomain.com`
- **Without domain**: `http://YOUR_EC2_IP`
- **Health check**: `http://YOUR_EC2_IP/_stcore/health`

##  Customization

### Modify Workflow
Edit `.github/workflows/deploy-to-ec2.yml` to:
- Change deployment conditions
- Add additional testing steps
- Modify Docker build arguments
- Add notification integrations

### Update Docker Configuration
The workflow creates production-ready configurations:
- **Health checks** for container monitoring
- **Security headers** via Caddy
- **Automatic SSL** certificates (with domain)
- **Volume persistence** for uploaded data

##  Additional Resources

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Docker Hub Documentation](https://docs.docker.com/docker-hub/)
- [AWS EC2 Documentation](https://docs.aws.amazon.com/ec2/)
- [Caddy Documentation](https://caddyserver.com/docs/)

##  Need Help?

If you encounter issues:
1. Check the troubleshooting section above
2. Review GitHub Actions logs
3. Verify all secrets are configured correctly
4. Ensure EC2 instance meets requirements