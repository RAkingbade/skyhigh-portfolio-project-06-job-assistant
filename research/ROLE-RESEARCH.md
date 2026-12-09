# Role Research: Junior Cloud Engineer (AWS-focused)

## 1. Target Role
- Title: Junior Cloud Engineer (also matching: DevOps Engineer, Site Reliability Engineer, Cloud Support Engineer at entry level)
- Focus: AWS, with emphasis on CI/CD and Infrastructure as Code
- Location: U.S. remote, or hybrid/on-site in the DMV (MD, VA, DC)
- Level: Entry / Junior (0-2 years, or "hands-on experience" with no year minimum)
- Clearance: Does not currently hold a clearance. Open to roles that require no clearance, and to roles that require one only if the employer will sponsor it ("ability to obtain"). Not targeting roles that require an active clearance on day one.

## 2. Postings Analyzed
All three were confirmed open on 2026-12-03 through the Greenhouse public API and reviewed by hand.

| # | Company | Title | Link | Location | Clearance |
|---|---------|-------|------|----------|-----------|
| 1 | Oddball | DevOps Engineer | https://job-boards.greenhouse.io/oddball/jobs/8210802003 | U.S. remote | May require ability to obtain |
| 2 | Oddball | Site Reliability Engineer | https://job-boards.greenhouse.io/oddball/jobs/8210795003 | U.S. remote | May require ability to obtain |
| 3 | Canonical | Cloud Support Engineer | https://job-boards.greenhouse.io/canonical/jobs/2456563 | Remote (U.S. eligible) | None |

Backup: Canonical, Associate Linux Support Engineer, https://job-boards.greenhouse.io/canonical/jobs/6448444

### How these were chosen
1. A script pulled 4,524 open jobs from Greenhouse and Lever company boards
2. Filtered by role words in the title, excluded senior titles, kept U.S. remote or DMV only, removed roles needing an active clearance
3. A human (me) opened the top 6 and checked: real cloud work, years required, clearance wording, U.S. eligibility
4. 3 were rejected on review (one was satellite systems engineering, one needed 5-7 years plus an active clearance even though the script rated it as a fit, one relied heavily on unfamiliar AWS GovCloud specialties)

## 3. In-Demand Keywords (12)
Counted with a keyword script against the full text of all 3 postings.

| Keyword | Postings (of 3) | Do I have it? | Proof / where I used it |
|---------|-----------------|---------------|--------------------------|
| Troubleshooting / incident response | 3 | Yes | Project 2: fixed EC2 free-tier and SSH key errors, diagnosed nginx with curl -v and systemctl; Project 3: verified pod self-healing; Jira helpdesk ticketing lab |
| Agile / Scrum | 3 | Yes | Certified ScrumMaster (CSM); running this capstone as tickets on a sprint board |
| AWS | 2 | Yes | Project 1: S3, CloudFront, IAM, AWS CLI; Project 2: VPC, EC2, security groups, NAT gateway, S3 |
| CI/CD (GitHub Actions, Jenkins) | 2 | Yes | Project 4: built a CI/CD pipeline; IAM module: researched GitHub Actions to AWS authentication with OIDC |
| Terraform / Infrastructure as Code | 2 | Yes | Project 2: reusable VPC module, 20 resources deployed and destroyed; Ansible module |
| Docker / containers | 2 | Yes | Project 3: Dockerfiles with non-root users and layer caching, Docker Compose, images on Docker Hub |
| Kubernetes | 2 | Yes | Project 3: Deployments, Services, ConfigMaps, Secrets, probes, scaling, rolling updates on minikube |
| Python / Bash scripting | 2 | Yes | Project 3: Flask apps in Python; Module 3: bash scripting; this capstone: job search scripts |
| Monitoring / observability | 2 | Yes | Project 5: set up CloudWatch, Prometheus, Grafana, alarms, and dashboards; Project 3: readiness and liveness probes |
| Customer communication | 2 | Yes | Member Advisor at SECU, managed 70+ client accounts |
| Linux | 1 | Yes | Daily driver: native Ubuntu on ThinkPad; Module 3 sysadmin (permissions, nginx, systemctl) |
| Networking (DNS, VPC, subnets) | 1 | Yes | Project 2: VPC, public/private subnets, route tables, NAT; Modules: CIDR, DNS/TTL, NACLs; Cisco Packet Tracer lab |

Also seen but not in the top 12: AWS GovCloud, Azure/GCP, documentation/runbooks.

## 4. Strong Resume: Callback vs. Filtered

### Gets a callback
- Uses the exact keywords from the posting (an ATS scans for them before a human ever reads the resume)
- Shows hands-on proof: GitHub links to real projects, with the tools named
- Bullets show results, not just duties ("Deployed X using Y, which did Z")
- Highlights troubleshooting and communication, which every posting asked for, not just tools
- States clearance eligibility plainly on federal contractor roles
- Lists certifications by name (e.g. CSM, AWS Cloud Practitioner)

### Gets filtered out
- Missing the posting's keywords
- One generic resume sent to every job
- Listing tools with no project or proof behind them
- Applying to "Jr" titles that actually require 3+ years, without addressing the gap
- Applying to roles that require an active clearance when you don't have one

### Market observations
- Truly junior cloud titles are rare. Of 4,524 open jobs scanned, none were clearly cloud/DevOps, 0-2 years, U.S. remote or DMV, and clearance-friendly by title alone
- Job titles can be misleading: a "Cloud Engineer Jr" posting required 3+ years
- Many DMV cloud roles are federal contracts needing an active clearance, sometimes with a polygraph
- Support and SRE roles that ask for "hands-on experience" instead of a year count are a realistic entry point

## 5. Target Profile (the engine optimizes toward this)
An entry-level cloud engineer focused on AWS who has built and deployed real infrastructure in hands-on projects: static site hosting with S3 and CloudFront, containerized apps with Docker and Kubernetes, and automated workflows with Python, Bash, and CI/CD pipelines. Comfortable in Linux, understands core networking (VPCs, subnets, DNS), and approaches problems with a troubleshooting mindset, and has set up monitoring and alerting with CloudWatch, Prometheus, and Grafana. Brings a professional edge most bootcamp graduates lack: two years in regulated financial services managing 175+ member accounts, and a Certified ScrumMaster credential, so she communicates clearly with customers and teammates and works naturally in Agile teams. Targets U.S. remote or DMV roles in DevOps, SRE, cloud support, or junior cloud engineering, with no clearance required or clearance sponsorship available.