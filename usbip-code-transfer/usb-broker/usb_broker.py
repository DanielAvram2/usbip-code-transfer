from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import usb.core
import usb.util
import os
import json

app = FastAPI()

def get_usb_devices():
    """Discover all USB devices and extract metadata"""
    devices = []
    
    for device in usb.core.find(find_all=True):
        try:
            metadata = {
                "bus": device.bus,
                "address": device.address,
                "vendor_id": hex(device.idVendor),
                "product_id": hex(device.idProduct),
                "manufacturer": usb.util.get_string(device, device.iManufacturer),
                "product": usb.util.get_string(device, device.iProduct),
                "serial": usb.util.get_string(device, device.iSerialNumber),
                "device_class": device.bDeviceClass,
                "device_subclass": device.bDeviceSubClass,
                "device_protocol": device.bDeviceProtocol,
                "max_packet_size": device.bMaxPacketSize0,
                "num_configurations": device.bNumConfigurations,
            }
            devices.append(metadata)
        except Exception as e:
            print(f"Error reading device {device.bus}:{device.address}: {e}")
    
    return devices

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.get("/devices")
async def list_devices():
    """List all USB devices with metadata"""
    try:
        devices = get_usb_devices()
        return {
            "count": len(devices),
            "devices": devices
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/devices/{vendor_id}/{product_id}")
async def get_device(vendor_id: str, product_id: str):
    """Get specific device by vendor and product ID"""
    try:
        vendor_id = int(vendor_id, 16)
        product_id = int(product_id, 16)
        
        devices = get_usb_devices()
        for device in devices:
            if int(device["vendor_id"], 16) == vendor_id and int(device["product_id"], 16) == product_id:
                return device
        
        raise HTTPException(status_code=404, detail="Device not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/devices/count")
async def device_count():
    """Get total USB device count"""
    try:
        devices = get_usb_devices()
        return {"count": len(devices)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)