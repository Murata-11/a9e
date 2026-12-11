"""Transcriptions of the Greengrass PDF's non-decorative embedded figures."""


def mermaid(body):
    fence = chr(96) * 3
    return f"{fence}mermaid\n{body.strip()}\n{fence}"


FIGURE_TEXT = {
    "51e95e095565": "Amazon Web Services Logo",
    "65daa34b10cf": mermaid("""
flowchart LR
    subgraph device["AWS IoT Greengrass core device"]
        iot["IoT Device"]
        subgraph stack[" "]
            apps["IoT Apps"]
            client["AWS IoT Greengrass client software"]
            clientNote["AWS IoT Greengrass enables local processing, messaging, data management, ML inference, and offers pre-built components to accelerate application development"]
        end
    end
    subgraph cloud["AWS Cloud"]
        service["AWS IoT Greengrass cloud service"]
        serviceNote["AWS IoT Greengrass helps you build, deploy, and manage your device software across your fleets of devices"]
    end
    lock["🔒"] --> device
    lock --> cloud
"""),
    "90835890c007": mermaid("""
flowchart LR
    thing["IoT thing group<br/>Organize from one to millions of Greengrass core devices."]
    subgraph edge["AWS IoT Greengrass core device"]
        subgraph components["Greengrass components"]
            lambda["Lambda function"]
            docker["Docker container"]
            runtime["Bring your own runtime"]
            more["...and more."]
        end
        client["AWS IoT Greengrass client software"]
        os["Operating system"]
    end
    subgraph cloud["AWS Cloud"]
        service["AWS IoT Greengrass cloud service<br/>AWS IoT Greengrass helps you build, deploy, and manage your device software across your fleets of devices."]
        subgraph other["...and more AWS services."]
            core["AWS IoT Core"]
            analytics["AWS IoT Analytics"]
            sagemaker["Amazon SageMaker"]
            watch["Amazon CloudWatch"]
            storage["Amazon Simple Storage Service (S3)"]
        end
    end
    service -->|Deploy 🔒| thing
    edge <-->|Data exchange 🔒| other
"""),
    "91ec92c8e16c": mermaid("""
flowchart LR
    a["Step 1<br/>Understand the differences between V1 and V2"]
    b["Step 2<br/>Choose your runtime (Greengrass nucleus or Greengrass nucleus lite)"]
    c["Step 3 - Option A<br/>Set up Greengrass nucleus test device"]
    d["Step 3 - Option B<br/>Set up Greengrass nucleus lite test device"]
    e["Step 4<br/>Upgrade V1 core devices to run V2"]
    a --> b
    b --> c --> e
    b --> d --> e
"""),
    "405cd1f20302": mermaid("""
flowchart TB
    a["Review what's different in V2"]
    b{"Do you require any of these event sources?<br/>• Local shadow service<br/>• Client device<br/>• Connector"}
    c["Use Greengrass nucleus"]
    d{"Does your device have sufficient compute resources?<br/>(e.g., more than 128 MB RAM)"}
    e["Choose either Greengrass nucleus or Greengrass nucleus lite"]
    f["Use Greengrass nucleus lite"]
    a --> b
    b -->|yes| c
    b -->|no| d
    d -->|yes| e
    d -->|no| f
"""),
    "05d9b91be905": """**Error connecting to WebSocket**

The connection was closed due to a failure to perform a TLS handshake

Try opening [https://localhost:1442](https://localhost:1442) and bypass any warnings, then reload this page. The WebSocket connection uses the same certificate as this page.""",
    "0d29c21f955b": mermaid("""
flowchart TB
    a["ThingGroupA<br/>ComponentA: 2.5.0<br/>ComponentB: 1.3.0"]
    b["ThingGroupB<br/>ComponentA: 2.5.0<br/>ComponentB: 1.3.0"]
    subgraph result["Component version requirement"]
        c["ComponentA: 2.5.0<br/>ComponentB: 1.3.0"]
        d["ComponentC: 1.0.0<br/>ComponentC: 2.0.0"]:::circled
        c ~~~ d
    end
    a --- result
    b --- result
    classDef circled stroke:red
"""),
    "cec058f38440": mermaid("""
flowchart TB
    a["Components required in deployment<br/>ComponentA: 2.5.0<br/>ComponentB: 1.3.0<br/>ComponentC: 1.0.0"]
    b["Component dependency requirement<br/>ComponentA → ComponentB >=1.0.0<br/>ComponentC → ComponentA #60;2.0.0"]
    subgraph result["Component version requirement"]
        c["ComponentA: 2.5.0<br/>ComponentA: #60;2.0.0"]:::circled
        d["ComponentB: 1.3.0<br/>ComponentB: >=1.0.0<br/>ComponentC: 1.0.0"]
        c ~~~ d
    end
    a --- result
    b --- result
    classDef circled stroke:red
"""),
    "0595a0894325": mermaid("""
flowchart LR
    subgraph stream["MessageStreamDefinition"]
        fields["name<br/>maximum stream size<br/>stream segment size<br/>time to live (TTL)<br/>flush on write"]
        persist["persistence"]
        full["strategy on full"]
        definition["export definition"]
    end
    persist --> p["Persistence"]
    full --> s["StrategyOnFull"]
    definition --> exp
    subgraph exp["ExportDefinition"]
        i["IoT Analytics configs"]
        k["Kinesis configs"]
        w["IoT SiteWise configs"]
        a["S3 configs"]
    end
    i -. list of .-> ic["IoTAnalyticsConfig"]
    k -. list of .-> kc["KinesisConfig"]
    w -. list of .-> wc["IoTSiteWiseConfig"]
    a -. list of .-> ac["S3ExportTaskExecutorConfig"]
"""),
    "2e65af375bd2": mermaid("""
flowchart TB
    a["Review the four non-root solutions"]
    b{"Do you have root access on your core device?"}
    c{"Do you need to specify different Linux users for components"}
    d{"Do you want Greengrass to run as root user with limited capabilities?"}
    one["Solution 1:<br/>No root access"]
    two["Solution 2:<br/>Non-root, single user"]
    three["Solution 3:<br/>Non-root, multi-user"]
    four["Solution 4:<br/>Root with limited capabilities"]
    a --> b
    b -->|no| one
    b -->|yes| c
    c -->|no| two
    c -->|yes| d
    d -->|no, run with non-root user| three
    d -->|yes| four
"""),
    "3fc3db03911e": mermaid("""
flowchart TB
    cloud["AWS IoT Core"]
    subgraph devices[" "]
        pc["Your computer (Win/Linux/Mac) running AWS IoT Device Tester for AWS IoT Greengrass"]
        device["AWS IoT Greengrass device being tested"]
        pc <-->|Computer connects using SSH| device
    end
    cloud --> pc
    cloud --> device
"""),
}
