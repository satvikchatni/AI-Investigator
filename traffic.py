import asyncio
import time
import httpx
uRL="http://127.0.0.1:8000"

CONCURRENCY=10

#without sem a huge batch could slam uRL 
sem=asyncio.Semaphore(CONCURRENCY) #set concurrency cap

#single-req worker

async def send_one(client:httpx.AsyncClient,sem,req):
    start=time.perf_counter()
    async with sem:
        try:
            res=await client.request(method=req["method"],url=req["path"],json=req.get("json"),params=req.get("params"))
           
            error=None
            status=res.status_code
        except httpx.HTTPError as exc:
            error=type(exc).__name__
            status=None
        t=(time.perf_counter()-start)*1000

            

    
    return {"latency":t,"path":req["path"],"error":error,"status":status}


batch=[
    {
        "method":"GET",
        "path":"/health"
    },
    {
        "method":"GET",
        "path":"/slow",
        "params":{
            "delay_ms":14
        }
    },
    {
        "method":"GET",
        "path":"/health"
    },
    {
        "method":"GET",
        "path":"/slow",
        "params":{
            "delay_ms":7
        }
    },
    {
        "method":"GET",
        "path":"/health"
    },
    {
        "method":"GET",
        "path":"/slow",
        "params":{
            "delay_ms":4
        }
    },
    {
        "method":"GET",
        "path":"/health"
    },
    {
        "method":"GET",
        "path":"/slow",
        "params":{
            "delay_ms":8
        }
    },
    {
        "method":"GET",
        "path":"/health"
    },
    {
        "method":"GET",
        "path":"/slow",
        "params":{
            "delay_ms":10
        }
    },
    {
        "method":"GET",
        "path":"/health"
    },
    {
        "method":"GET",
        "path":"/slow",
        "params":{
            "delay_ms":5
        }
    },
    {
        "method":"GET",
        "path":"/health"
    },
    {
        "method":"GET",
        "path":"/slow",
        "params":{
            "delay_ms":6
        }
    },
    {
        "method":"GET",
        "path":"/health"
    },
    {
        "method":"GET",
        "path":"/slow",
        "params":{
            "delay_ms":12
        }
    }
]
async def main():
    async with httpx.AsyncClient(base_url=uRL,timeout=5) as client:
        tasks=[]
        for r in batch:
            tasks.append(send_one(client=client,sem=sem,req=r))
        start=time.perf_counter()

        result=await asyncio.gather(*tasks)
        end=(time.perf_counter()-start)*1000

        errs=[r["error"] for r in result if r["error"] is not None]
        err_Count={}
        for e in errs:
            err_Count[e]=err_Count.get(e,0)+1
        status=[r["status"] for r in result if r["status"] is not None]
        # status_Count=len(status)
        status_Count={}
        for s in status:
            status_Count[s]=status_Count.get(s,0)+1
        latencies=[r["latency"] for r in result]

        maximum=None;minimum=None;avg=None
        if latencies:
            minimum=min(latencies)
            maximum=max(latencies)
            avg=sum(latencies)/len(latencies)
        print({
            "end":end,
            "status_Count":status_Count,
            "err_Count":err_Count,
            "latencies":{
                "max":maximum,
                "min":minimum,
                "avg":avg
            }
        })

if __name__=="__main__":
    asyncio.run(main())