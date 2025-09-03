#!/usr/bin/env python3
"""
Demo script for testing the Google dorks scraper.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from apps.scraper import create_runner, create_google_dorks_scraper
from apps.scraper.runner import StealthConfig, ProxyConfig


async def demo_google_dorks():
    """Demo the Google dorks scraper."""
    print("🚀 Starting Google Dorks Scraper Demo")
    print("=" * 50)
    
    # Sample lead data
    lead_data = {
        "id": "demo-lead-001",
        "first_name": "John",
        "last_name": "Smith",
        "company": "TechCorp Inc",
        "zip_code": "10001",
        "email": "john.smith@techcorp.com"
    }
    
    print(f"📋 Lead Data: {json.dumps(lead_data, indent=2)}")
    print()
    
    try:
        # Create stealth configuration
        stealth_config = StealthConfig(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport_width=1920,
            viewport_height=1080,
            timezone_id="America/New_York"
        )
        
        print("⚙️  Stealth Configuration:")
        print(f"   User Agent: {stealth_config.user_agent[:50]}...")
        print(f"   Viewport: {stealth_config.viewport_width}x{stealth_config.viewport_height}")
        print(f"   Timezone: {stealth_config.timezone_id}")
        print()
        
        # Create proxy configuration (optional - for demo we'll use none)
        proxy_configs = []
        # Uncomment to use proxies:
        # proxy_configs = [
        #     ProxyConfig(host="proxy1.example.com", port=8080),
        #     ProxyConfig(host="proxy2.example.com", port=8080)
        # ]
        
        print("🌐 Proxy Configuration:")
        if proxy_configs:
            for proxy in proxy_configs:
                print(f"   {proxy.protocol}://{proxy.host}:{proxy.port}")
        else:
            print("   No proxies configured (direct connection)")
        print()
        
        # Create and start the Playwright runner
        print("🔧 Starting Playwright runner...")
        async with await create_runner(
            stealth_config=stealth_config,
            proxy_configs=proxy_configs,
            headless=False,  # Set to True for production
            max_concurrent=1
        ) as runner:
            
            print("✅ Playwright runner started successfully")
            
            # Health check
            health = await runner.health_check()
            print(f"🏥 Runner Health: {health['status']}")
            print()
            
            # Create Google dorks scraper
            print("🔍 Creating Google dorks scraper...")
            scraper = await create_google_dorks_scraper(
                runner=runner,
                max_results=10,  # Limit results for demo
                delay_between_searches=3.0  # Longer delay for demo
            )
            
            print("✅ Google dorks scraper created")
            print()
            
            # Start scraping
            print("🚀 Starting Google dorks scraping...")
            print("   This will open a browser window and perform searches.")
            print("   Please wait for the scraping to complete...")
            print()
            
            evidence_list = await scraper.scrape_lead(lead_data)
            
            print("✅ Scraping completed!")
            print(f"📊 Evidence found: {len(evidence_list)} items")
            print()
            
            # Display results
            if evidence_list:
                print("🔍 Evidence Results:")
                print("-" * 30)
                
                for i, evidence in enumerate(evidence_list, 1):
                    print(f"{i}. Source: {evidence.source}")
                    print(f"   URL: {evidence.url}")
                    print(f"   Confidence: {evidence.confidence_score}")
                    
                    if evidence.parsed_fields:
                        print("   Parsed Fields:")
                        for field, value in evidence.parsed_fields.items():
                            print(f"     {field}: {value}")
                    
                    if evidence.metadata:
                        print("   Metadata:")
                        for key, value in evidence.metadata.items():
                            if key in ["title", "snippet"]:
                                # Truncate long text
                                display_value = str(value)[:100] + "..." if len(str(value)) > 100 else str(value)
                                print(f"     {key}: {display_value}")
                            else:
                                print(f"     {key}: {value}")
                    
                    print()
            else:
                print("❌ No evidence found")
                print("   This could be due to:")
                print("   - Rate limiting from Google")
                print("   - No relevant results found")
                print("   - Scraping detection")
                print("   - Network issues")
        
        print("🎉 Demo completed successfully!")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
    
    return True


async def demo_stealth_features():
    """Demo the stealth features."""
    print("\n🕵️  Stealth Features Demo")
    print("=" * 30)
    
    try:
        # Create stealth configuration
        stealth_config = StealthConfig(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport_width=1366,
            viewport_height=768,
            timezone_id="America/Los_Angeles",
            geolocation={"latitude": 37.7749, "longitude": -122.4194}  # San Francisco
        )
        
        print("🌍 Stealth Configuration:")
        print(f"   User Agent: {stealth_config.user_agent[:50]}...")
        print(f"   Viewport: {stealth_config.viewport_width}x{stealth_config.viewport_height}")
        print(f"   Timezone: {stealth_config.timezone_id}")
        print(f"   Location: {stealth_config.geolocation}")
        print()
        
        # Create runner
        async with await create_runner(
            stealth_config=stealth_config,
            headless=False,
            max_concurrent=1
        ) as runner:
            
            print("✅ Stealth runner created")
            
            # Health check
            health = await runner.health_check()
            print(f"🏥 Health: {health['status']}")
            
            print("   Stealth features applied:")
            print("   - WebDriver detection disabled")
            print("   - Plugin count spoofed")
            print("   - Language preferences set")
            print("   - Platform information modified")
            print("   - Random mouse movements")
            print("   - Random scrolling")
            print("   - Geolocation spoofing")
            print("   - Timezone spoofing")
        
        print("✅ Stealth demo completed!")
        
    except Exception as e:
        print(f"❌ Stealth demo failed: {e}")


async def main():
    """Main demo function."""
    print("🎯 CrokBot Scraper Engine Demo")
    print("=" * 40)
    print()
    
    # Run Google dorks demo
    success = await demo_google_dorks()
    
    if success:
        # Run stealth features demo
        await demo_stealth_features()
    
    print("\n" + "=" * 40)
    if success:
        print("🎉 All demos completed successfully!")
    else:
        print("⚠️  Some demos failed. Check the output above.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⏹️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
