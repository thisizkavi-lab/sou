"""Verify actual deployed Artico/Sou scene coverage and the simplified section heading."""
import sys
import time
from playwright.sync_api import sync_playwright
app=sys.argv[1] if len(sys.argv)>1 else 'artico'
base='https://thisizkavi-lab.github.io/'+('sou' if app=='sou' else 'artico-web')+'/'
route='social' if app=='sou' else 'lesson'
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for width,height in [(1280,900),(390,844)]:
        page=browser.new_page(viewport={'width':width,'height':height},is_mobile=width<500,has_touch=width<500)
        errors=[];failed=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('response',lambda r:failed.append((r.status,r.url)) if r.status>=400 and r.url.startswith(base) else None)
        text_scenes = ["l18-conv-2","l34-conv-2","l41-conv-2","l48-conv-2","l66-conv-2","l74-conv-2","l90-conv-2","l94-conv-1","l94-conv-2","l98-conv-1","l108-conv-1"] if app=='sou' else []
        spoken_scenes = [(10,'l10-conv-1'),(62,'l62-conv-2'),(110,'l110-conv-1'),(117,'l117-conv-1'),(143,'l143-conv-2'),(145,'l145-conv-2')]
        for chapter,scene_id in spoken_scenes + [(int(s.split('-')[0][1:]),s) for s in text_scenes]:
            for attempt in range(12):
                try:
                    errors.clear();failed.clear()
                    page.goto(base+'?scenecheck='+str(time.time_ns())+f'#/{route}/{chapter}/study',wait_until='domcontentloaded',timeout=40000)
                    scene=page.locator('#'+scene_id)
                    scene.scroll_into_view_if_needed(timeout=25000)
                    stage=scene.locator('.pia-stage3d-mount.is-ready[data-directed=true]')
                    stage.wait_for(timeout=30000)
                    if chapter==10:
                        assert not page.locator('.ar-section-head-art').count()
                    assert stage.get_attribute('data-directed')=='true'
                    if scene_id in text_scenes:
                        thread=scene.locator('.pia-message-thread')
                        assert thread.is_visible() and thread.locator('.pia-dialogue-turn').count()>=2, scene_id
                        assert thread.locator('[aria-current=true]').count()==1, scene_id
                        assert stage.bounding_box()['height']>=300, scene_id
                    break
                except Exception:
                    if attempt==11:raise
                    time.sleep(3)
            scene.get_by_role('button',name='Next line',exact=True).click()
            page.wait_for_function("(id)=>document.querySelector('#'+id+' .pia-stage3d-mount')?.dataset.directedTurn?.endsWith('-t2')",arg=scene_id,timeout=15000)
            if scene_id in text_scenes:
                assert scene.locator('.pia-message-thread [aria-current=true]').get_attribute('id').endswith('-t2'), scene_id
            assert not errors,(app,width,scene_id,errors)
            assert not failed,(app,width,scene_id,failed)
            print('PUBLIC_SCENE_VERIFIED',app,width,scene_id,flush=True)
        page.close()
    browser.close()
