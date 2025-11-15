# Backend Intern Candidate Screening Assessment

Hello! This repository contains my solution for the take-home assessment.

### Project Structure
* **/task-1-cache/**: Contains the Python source code and the written report for Task 1.
* **This README**: Contains the "How to Run" instructions for Task 1 and the complete answer for Task 2.

---

## Task 1: In-Memory Cache

### 🏃 How to Run My Code

The solution is written in **Python 3**.

1.  **Prerequisites:** No external libraries are needed.
2.  **Navigate to the folder:**
    ```bash
    cd task-1-cache
    ```
3.  **Run the example file:**
    ```bash
    python main.py
    ```
    (This will run the example scenarios from the prompt and print the cache's state at each step.)

### 📝 Task 1: Written Report

The detailed explanation for Task 1 (design, data structures, complexity, etc.) is located in the report file:
**[Go to Task 1 Report](./task-1-cache/task-1-report.md)**

---

## Task 2: Design Pattern Application

The most appropriate design pattern for this scenario is the **Observer Pattern**.

### Overview of the Pattern

The **Observer Pattern** (also known as Publish-Subscribe or Pub/Sub) defines a one-to-many dependency between objects. When one object, called the **Subject** (or Publisher), changes its state or triggers an event, all its dependent objects, called **Observers** (or Subscribers), are notified and updated automatically. The Subject only knows that its Observers implement a specific `Observer` interface.

### Application in this Context

1.  **Subject (Publisher):**
    * This would be the `DocumentUploader` class.
    * It maintains a list of registered observers: `List<DocumentObserver> observers`.
    * It provides methods: `register_observer(observer)` and `unregister_observer(observer)`.
    * It calls a private `notify_observers(document_info)` method after a successful upload.

2.  **Observer (Subscriber) Interface:**
    * We would define an interface, `DocumentObserver`.
    * It has one method: `update(document_info: Document)`.

3.  **Concrete Observers (Subscribers):**
    * `AnalyticsModule` implements `DocumentObserver`: Its `update` method starts the document processing.
    * `AlertsModule` implements `DocumentObserver`: Its `update` method sends emails to users.
    * `AuditLoggingModule` implements `DocumentObserver`: Its `update` method records the upload event.

#### Pseudocode Outline

```java
// 1. The Observer Interface
interface DocumentObserver {
    void update(Document document);
}

// 2. The Subject (Publisher)
class DocumentUploader {
    private List<DocumentObserver> observers = new ArrayList<>();

    public void register_observer(DocumentObserver observer) {
        observers.add(observer);
    }

    // (unregister method...)

    private void notify_observers(Document document) {
        for (DocumentObserver observer : observers) {
            observer.update(document);
        }
    }

    public void handle_upload(File file) {
        Document new_document = save_file(file);
        notify_observers(new_document);
    }
}

// 3. Concrete Observers (Subscribers)
class AnalyticsModule implements DocumentObserver {
    @Override
    public void update(Document document) {
        // ... queue analytics job ...
    }
}

class AlertsModule implements DocumentObserver {
    @Override
    public void update(Document document) {
        // ... find interested users and send emails ...
    }
}

### How This Design Achieves Loose Coupling

This pattern creates **loose coupling** between the `DocumentUploader` and the various notification modules.

* The `DocumentUploader` (Subject) has **no direct reference** to `AnalyticsModule` or `AlertsModule`. It only holds a list of objects that conform to the `DocumentObserver` *interface*.
* **Extensibility:** If we want to add a new `ComplianceModule`, we simply create the new class and register it with the `uploader`. **No changes are needed** to the `DocumentUDploader`'s core logic.
* **Maintainability:** If we disable the `AlertsModule`, we just unregister it. The upload process and all other modules continue to function without modification.