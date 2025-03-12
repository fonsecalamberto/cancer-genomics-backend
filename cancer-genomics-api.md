# Cancer Genomics API Documentation

## Overview

The Cancer Genomics API provides a comprehensive system for managing genomic testing workflows, including patient records, sample collection, order processing, and test results. This document outlines the core processes and data models that make up the system.

## Core Entities

### Patients
Patients are individuals who undergo genomic testing. Each patient has:
- Unique patient code (e.g., HOSP-########)
- Personal information (first name, last name, middle name, suffix)
- Birth date
- Sex (Male, Female, Other)
- Associated samples

### Samples
Biological specimens collected from patients for genomic analysis:
- Unique sample code (e.g., PGC-#####-###)
- Sample barcode for tracking
- Sample collection date
- Sample type
- Status tracking (FOR RECEIVING, RECEIVED, PASSED/FAILED INSPECTION, etc.)
- Reference to patient
- Reference to associated service
- Association with batch order (if applicable)

### Orders
Requests for genomic testing services:
- Unique order code (e.g., PGC-#####)
- Reference to sample
- Reference to patient
- Status tracking through workflow stages:
  - DRAFT
  - SUBMITTED
  - CONFIRMED
  - FOR_INSPECTION
  - FOR_PROCESSING
  - PROCESSING
  - FOR_APPROVAL
  - COMPLETE
- Reference to requested service

### Batch Orders
Groupings of multiple patient samples for processing:
- Ability to manage multiple samples in one batch
- References to associated patients

### Services
Genomic tests offered by the laboratory:
- Name of service
- Price
- Custom fields for results and metadata

### Users
System users (healthcare providers, lab technicians, administrators):
- Authentication and authorization
- User management

## Workflow Processes

### 1. Patient Registration
- Create new patient records
- Store demographic and identifying information
- Generate unique patient identifiers

### 2. Sample Collection and Management
- Record sample collection details
- Assign unique sample identifiers
- Track sample status throughout processing

### 3. Order Processing
- Create test orders linked to patients and samples
- Associate samples with specific genomic tests
- Track order status through the testing pipeline

### 4. Batch Processing
- Group related samples for efficient processing
- Manage batch workflow states

### 5. Results and Reporting
- Record test results
- Generate reports
- Deliver results to healthcare providers

## API Endpoints

### Patient Management
- `POST /patients` - Create new patient records
- `GET /patients/{id}` - Retrieve patient information

### Sample Management
- `POST /samples` - Register new samples
- `GET /samples/{id}` - Retrieve sample information

### Order Management
- `POST /orders` - Create new test orders
- `GET /orders/{id}` - Retrieve order status and details

### Batch Order Management
- `POST /batchOrders` - Create new batch orders
- `GET /batchOrders/{id}` - Retrieve batch order information
- `GET /batchOrders/{id}/patients` - List patients in a batch

### Service Management
- `POST /services` - Register new genomic testing services
- `GET /services/{id}` - Retrieve service details

### User Management
- `POST /users` - Create new system users
- `GET /users/{id}` - Retrieve user information

## Data Flow

1. **Patient Registration** → Patient record created
2. **Sample Collection** → Sample registered and linked to patient
3. **Order Creation** → Order created linking patient, sample, and service
4. **Sample Processing** → Sample status updated through workflow stages
5. **Results Recording** → Test results recorded against the order
6. **Order Completion** → Order marked as complete with results available

## Security Considerations

- Authentication required for all API endpoints
- Role-based access control for different user types
- Secure handling of patient health information
- Audit trails for all system actions

## Integration Points

- Laboratory Information Management Systems (LIMS)
- Electronic Health Records (EHR)
- Billing systems
- Reporting and analytics platforms 