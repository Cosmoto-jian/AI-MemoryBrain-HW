/**
 * MemoryBrain 3D 引擎 - Three.js实现
 * 创意艺术风格的3D记忆网络可视化
 */

class MemoryBrain3D {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.scene = null;
        this.camera = null;
        this.renderer = null;
        this.nodes = new Map();
        this.connections = [];
        this.particleSystem = null;
        this.clock = new THREE.Clock();
        this.mouse = new THREE.Vector2();
        this.raycaster = new THREE.Raycaster();
        this.selectedNode = null;
        this.isDragging = false;
        this.lastMousePosition = new THREE.Vector2();

        this.init();
    }

    init() {
        this.setupScene();
        this.setupCamera();
        this.setupRenderer();
        this.setupLights();
        this.setupControls();
        this.createParticleBackground();
        this.setupEventListeners();
        this.animate();
    }

    setupScene() {
        this.scene = new THREE.Scene();
        this.scene.background = new THREE.Color(0x0A0A0F);
        this.scene.fog = new THREE.FogExp2(0x0A0A0F, 0.015);
    }

    setupCamera() {
        const aspect = this.container.clientWidth / this.container.clientHeight;
        this.camera = new THREE.PerspectiveCamera(75, aspect, 0.1, 1000);
        this.camera.position.set(0, 50, 150);
        this.camera.lookAt(0, 0, 0);
    }

    setupRenderer() {
        this.renderer = new THREE.WebGLRenderer({
            canvas: document.getElementById('renderCanvas'),
            antialias: true,
            alpha: true
        });
        this.renderer.setSize(this.container.clientWidth, this.container.clientHeight);
        this.renderer.setPixelRatio(window.devicePixelRatio);
        this.renderer.shadowMap.enabled = true;
        this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;

        // 添加后期处理效果
        this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
        this.renderer.toneMappingExposure = 1.0;
    }

    setupLights() {
        // 环境光
        const ambientLight = new THREE.AmbientLight(0x404040, 0.3);
        this.scene.add(ambientLight);

        // 主光源
        const mainLight = new THREE.DirectionalLight(0x6C63FF, 0.8);
        mainLight.position.set(50, 50, 50);
        mainLight.castShadow = true;
        mainLight.shadow.mapSize.width = 2048;
        mainLight.shadow.mapSize.height = 2048;
        this.scene.add(mainLight);

        // 点光源阵列
        const colors = [0xFF6B6B, 0x4ECDC4, 0x45B7D1, 0x96CEB4];
        for (let i = 0; i < 8; i++) {
            const light = new THREE.PointLight(
                colors[i % colors.length],
                0.5,
                200
            );
            const angle = (i / 8) * Math.PI * 2;
            light.position.set(
                Math.cos(angle) * 100,
                20 + Math.sin(i) * 30,
                Math.sin(angle) * 100
            );
            this.scene.add(light);
        }

        // 聚光灯
        const spotLight = new THREE.SpotLight(0xFFFFFF, 0.5);
        spotLight.position.set(0, 100, 0);
        spotLight.angle = Math.PI / 4;
        spotLight.penumbra = 0.1;
        spotLight.decay = 2;
        spotLight.distance = 200;
        spotLight.castShadow = true;
        this.scene.add(spotLight);
    }

    setupControls() {
        // 鼠标控制
        this.controls = {
            rotate: { x: 0, y: 0 },
            zoom: 1,
            pan: { x: 0, y: 0 }
        };
    }

    createParticleBackground() {
        const particleCount = 1000;
        const positions = new Float32Array(particleCount * 3);
        const colors = new Float32Array(particleCount * 3);
        const sizes = new Float32Array(particleCount);

        const colorArray = [
            new THREE.Color(0x6C63FF),
            new THREE.Color(0xFF6B6B),
            new THREE.Color(0x4ECDC4),
            new THREE.Color(0x45B7D1)
        ];

        for (let i = 0; i < particleCount; i++) {
            const i3 = i * 3;

            // 位置
            positions[i3] = (Math.random() - 0.5) * 400;
            positions[i3 + 1] = (Math.random() - 0.5) * 400;
            positions[i3 + 2] = (Math.random() - 0.5) * 400;

            // 颜色
            const color = colorArray[Math.floor(Math.random() * colorArray.length)];
            colors[i3] = color.r;
            colors[i3 + 1] = color.g;
            colors[i3 + 2] = color.b;

            // 大小
            sizes[i] = Math.random() * 2 + 0.5;
        }

        const geometry = new THREE.BufferGeometry();
        geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
        geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
        geometry.setAttribute('size', new THREE.BufferAttribute(sizes, 1));

        const material = new THREE.PointsMaterial({
            size: 2,
            vertexColors: true,
            transparent: true,
            opacity: 0.6,
            blending: THREE.AdditiveBlending
        });

        this.particleSystem = new THREE.Points(geometry, material);
        this.scene.add(this.particleSystem);
    }

    setupEventListeners() {
        // 窗口大小调整
        window.addEventListener('resize', () => this.onWindowResize());

        // 鼠标事件
        this.container.addEventListener('mousedown', (event) => this.onMouseDown(event));
        this.container.addEventListener('mousemove', (event) => this.onMouseMove(event));
        this.container.addEventListener('mouseup', (event) => this.onMouseUp(event));
        this.container.addEventListener('wheel', (event) => this.onMouseWheel(event));

        // 触摸事件
        this.container.addEventListener('touchstart', (event) => this.onTouchStart(event));
        this.container.addEventListener('touchmove', (event) => this.onTouchMove(event));
        this.container.addEventListener('touchend', (event) => this.onTouchEnd(event));
    }

    onWindowResize() {
        const aspect = this.container.clientWidth / this.container.clientHeight;
        this.camera.aspect = aspect;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(this.container.clientWidth, this.container.clientHeight);
    }

    onMouseDown(event) {
        this.isDragging = true;
        this.lastMousePosition.set(event.clientX, event.clientY);

        // 射线检测
        this.updateRaycaster(event);
        const intersects = this.raycaster.intersectObjects(Array.from(this.nodes.values()));

        if (intersects.length > 0) {
            this.selectedNode = intersects[0].object;
            this.onNodeSelected(this.selectedNode);
        } else {
            this.selectedNode = null;
            this.onNodeDeselected();
        }
    }

    onMouseMove(event) {
        this.mouse.set(
            (event.clientX / window.innerWidth) * 2 - 1,
            -(event.clientY / window.innerHeight) * 2 + 1
        );

        if (this.isDragging && this.selectedNode) {
            // 拖拽节点
            this.updateRaycaster(event);
            const intersects = this.raycaster.intersectObject(new THREE.Plane(new THREE.Vector3(0, 0, 1), 0));
            if (intersects.length > 0) {
                const newPosition = intersects[0].point;
                this.selectedNode.position.copy(newPosition);
                this.updateNodeConnections(this.selectedNode);
            }
        } else if (this.isDragging) {
            // 旋转场景
            const deltaX = event.clientX - this.lastMousePosition.x;
            const deltaY = event.clientY - this.lastMousePosition.y;

            this.controls.rotate.x += deltaY * 0.005;
            this.controls.rotate.y += deltaX * 0.005;

            this.lastMousePosition.set(event.clientX, event.clientY);
        }

        // 更新射线检测器
        this.updateRaycaster(event);
        const intersects = this.raycaster.intersectObjects(Array.from(this.nodes.values()));

        // 鼠标悬停效果
        this.container.style.cursor = intersects.length > 0 ? 'pointer' : 'grab';
    }

    onMouseUp(event) {
        this.isDragging = false;
        this.selectedNode = null;
    }

    onMouseWheel(event) {
        event.preventDefault();
        this.controls.zoom += event.deltaY * 0.001;
        this.controls.zoom = Math.max(0.5, Math.min(3, this.controls.zoom));
    }

    onTouchStart(event) {
        if (event.touches.length === 1) {
            this.isDragging = true;
            this.lastMousePosition.set(event.touches[0].clientX, event.touches[0].clientY);
        }
    }

    onTouchMove(event) {
        if (event.touches.length === 1 && this.isDragging) {
            const deltaX = event.touches[0].clientX - this.lastMousePosition.x;
            const deltaY = event.touches[0].clientY - this.lastMousePosition.y;

            this.controls.rotate.x += deltaY * 0.01;
            this.controls.rotate.y += deltaX * 0.01;

            this.lastMousePosition.set(event.touches[0].clientX, event.touches[0].clientY);
        }
    }

    onTouchEnd(event) {
        this.isDragging = false;
    }

    updateRaycaster(event) {
        this.mouse.set(
            (event.clientX / window.innerWidth) * 2 - 1,
            -(event.clientY / window.innerHeight) * 2 + 1
        );
        this.raycaster.setFromCamera(this.mouse, this.camera);
    }

    createMemoryNode(data) {
        const geometry = new THREE.SphereGeometry(data.size / 10, 32, 32);

        // 创建发光材质
        const material = new THREE.MeshPhongMaterial({
            color: new THREE.Color(data.color),
            emissive: new THREE.Color(data.color),
            emissiveIntensity: 0.3,
            shininess: 100,
            transparent: true,
            opacity: 0.9
        });

        const node = new THREE.Mesh(geometry, material);
        node.position.set(data.position.x, data.position.y, data.position.z);
        node.userData = data;
        node.castShadow = true;
        node.receiveShadow = true;

        // 添加发光环
        const ringGeometry = new THREE.RingGeometry(data.size / 10 + 2, data.size / 10 + 4, 32);
        const ringMaterial = new THREE.MeshBasicMaterial({
            color: new THREE.Color(data.color),
            transparent: true,
            opacity: 0.3,
            side: THREE.DoubleSide
        });
        const ring = new THREE.Mesh(ringGeometry, ringMaterial);
        ring.rotation.x = Math.PI / 2;
        ring.position.copy(node.position);
        ring.userData = { isRing: true, parentNode: node };
        this.scene.add(ring);

        // 存储节点引用
        this.nodes.set(data.id, node);
        this.scene.add(node);

        return node;
    }

    createConnection(sourceNode, targetNode, strength = 1) {
        const points = [];
        points.push(sourceNode.position.clone());

        // 创建贝塞尔曲线点
        const midPoint = new THREE.Vector3().addVectors(
            sourceNode.position,
            targetNode.position
        ).multiplyScalar(0.5);

        // 添加高度变化使连接更美观
        midPoint.y += strength * 10;
        points.push(midPoint);
        points.push(targetNode.position.clone());

        const curve = new THREE.QuadraticBezierCurve3(
            points[0], points[1], points[2]
        );

        const geometry = new THREE.TubeGeometry(curve, 20, 0.2 * strength, 8, false);
        const material = new THREE.MeshBasicMaterial({
            color: this.getConnectionColor(sourceNode, targetNode),
            transparent: true,
            opacity: 0.6,
            side: THREE.DoubleSide
        });

        const connection = new THREE.Mesh(geometry, material);
        connection.userData = {
            source: sourceNode,
            target: targetNode,
            strength: strength
        };

        this.connections.push(connection);
        this.scene.add(connection);

        return connection;
    }

    getConnectionColor(sourceNode, targetNode) {
        const sourceColor = new THREE.Color(sourceNode.material.color);
        const targetColor = new THREE.Color(targetNode.material.color);
        return sourceColor.lerp(targetColor, 0.5);
    }

    updateNodeConnections(node) {
        // 更新与该节点相关的所有连接
        this.connections.forEach(connection => {
            if (connection.userData.source === node || connection.userData.target === node) {
                this.updateConnectionGeometry(connection);
            }
        });
    }

    updateConnectionGeometry(connection) {
        const { source, target } = connection.userData;

        const points = [];
        points.push(source.position.clone());

        const midPoint = new THREE.Vector3().addVectors(
            source.position,
            target.position
        ).multiplyScalar(0.5);

        midPoint.y += connection.userData.strength * 10;
        points.push(midPoint);
        points.push(target.position.clone());

        const curve = new THREE.QuadraticBezierCurve3(
            points[0], points[1], points[2]
        );

        const newGeometry = new THREE.TubeGeometry(curve, 20, 0.2 * connection.userData.strength, 8, false);
        connection.geometry.dispose();
        connection.geometry = newGeometry;
    }

    loadNetworkData(networkData) {
        // 清除现有节点和连接
        this.clearNetwork();

        // 创建节点
        networkData.nodes.forEach(nodeData => {
            this.createMemoryNode(nodeData);
        });

        // 创建连接
        networkData.connections.forEach(connectionData => {
            const sourceNode = this.nodes.get(connectionData.source);
            const targetNode = this.nodes.get(connectionData.target);
            if (sourceNode && targetNode) {
                this.createConnection(sourceNode, targetNode, connectionData.strength);
            }
        });

        // 启动力导向布局动画
        this.startForceLayout();
    }

    clearNetwork() {
        // 清除节点
        this.nodes.forEach(node => {
            this.scene.remove(node);
            if (node.geometry) node.geometry.dispose();
            if (node.material) node.material.dispose();
        });
        this.nodes.clear();

        // 清除连接
        this.connections.forEach(connection => {
            this.scene.remove(connection);
            if (connection.geometry) connection.geometry.dispose();
            if (connection.material) connection.material.dispose();
        });
        this.connections = [];
    }

    startForceLayout() {
        // 简化的力导向布局
        const nodes = Array.from(this.nodes.values());
        const iterations = 100;

        for (let i = 0; i < iterations; i++) {
            setTimeout(() => {
                this.applyForces(nodes);
            }, i * 10);
        }
    }

    applyForces(nodes) {
        const center = new THREE.Vector3(0, 0, 0);
        const repulsionStrength = 500;
        const attractionStrength = 0.01;
        const damping = 0.9;

        nodes.forEach(node => {
            // 排斥力（远离中心和其他节点）
            const toCenter = new THREE.Vector3().subVectors(node.position, center);
            const centerDistance = toCenter.length();
            if (centerDistance > 0) {
                toCenter.normalize().multiplyScalar(repulsionStrength / (centerDistance * centerDistance));
                node.userData.velocity = node.userData.velocity || new THREE.Vector3();
                node.userData.velocity.add(toCenter);
            }

            // 节点间排斥力
            nodes.forEach(otherNode => {
                if (node !== otherNode) {
                    const diff = new THREE.Vector3().subVectors(node.position, otherNode.position);
                    const distance = diff.length();
                    if (distance > 0 && distance < 50) {
                        diff.normalize().multiplyScalar(100 / (distance * distance));
                        node.userData.velocity.add(diff);
                    }
                }
            });

            // 应用速度
            if (node.userData.velocity) {
                node.userData.velocity.multiplyScalar(damping);
                node.position.add(node.userData.velocity);
            }
        });

        // 更新连接几何体
        this.connections.forEach(connection => {
            this.updateConnectionGeometry(connection);
        });
    }

    animate() {
        requestAnimationFrame(() => this.animate());

        const delta = this.clock.getDelta();

        // 更新相机位置
        this.updateCamera(delta);

        // 更新粒子系统
        if (this.particleSystem) {
            this.particleSystem.rotation.y += 0.0005;
            this.particleSystem.rotation.x += 0.0002;
        }

        // 更新节点动画
        this.updateNodeAnimations(delta);

        // 更新连接动画
        this.updateConnectionAnimations(delta);

        // 执行Tween动画
        TWEEN.update();

        this.renderer.render(this.scene, this.camera);
    }

    updateCamera(delta) {
        const time = this.clock.getElapsedTime();

        // 平滑的相机运动
        const targetRotationX = this.controls.rotate.x;
        const targetRotationY = this.controls.rotate.y;
        const targetZoom = this.controls.zoom;

        // 插值到目标位置
        this.camera.position.x += (Math.sin(targetRotationY) * 150 * targetZoom - this.camera.position.x) * 0.05;
        this.camera.position.y += (50 * targetZoom - this.camera.position.y) * 0.05;
        this.camera.position.z += (Math.cos(targetRotationY) * 150 * targetZoom - this.camera.position.z) * 0.05;

        this.camera.lookAt(0, 0, 0);
    }

    updateNodeAnimations(delta) {
        this.nodes.forEach(node => {
            const time = this.clock.getElapsedTime();

            // 脉动效果
            const scale = 1 + Math.sin(time * 2 + node.position.x) * 0.1;
            node.scale.set(scale, scale, scale);

            // 发光强度变化
            if (node.material.emissive) {
                node.material.emissiveIntensity = 0.3 + Math.sin(time * 3 + node.position.z) * 0.2;
            }
        });
    }

    updateConnectionAnimations(delta) {
        this.connections.forEach(connection => {
            const time = this.clock.getElapsedTime();

            // 透明度动画
            const opacity = 0.4 + Math.sin(time * 2 + connection.position.x) * 0.2;
            if (connection.material.opacity !== opacity) {
                connection.material.opacity = opacity;
            }
        });
    }

    onNodeSelected(node) {
        // 高亮选中的节点
        new TWEEN.Tween(node.scale)
            .to({ x: 1.5, y: 1.5, z: 1.5 }, 300)
            .easing(TWEEN.Easing.Quadratic.Out)
            .start();

        // 显示节点信息
        if (window.showNodeDetails) {
            window.showNodeDetails(node.userData);
        }
    }

    onNodeDeselected() {
        // 如果有之前选中的节点，恢复原状
        if (this.selectedNode) {
            new TWEEN.Tween(this.selectedNode.scale)
                .to({ x: 1, y: 1, z: 1 }, 300)
                .easing(TWEEN.Easing.Quadratic.Out)
                .start();
        }

        // 隐藏节点信息
        if (window.hideNodeDetails) {
            window.hideNodeDetails();
        }
    }

    highlightNodesByTheme(theme) {
        this.nodes.forEach(node => {
            const isMatch = node.userData.theme === theme;
            const targetOpacity = isMatch ? 1.0 : 0.3;
            const targetScale = isMatch ? 1.2 : 0.8;

            new TWEEN.Tween(node.material)
                .to({ opacity: targetOpacity }, 500)
                .start();

            new TWEEN.Tween(node.scale)
                .to({ x: targetScale, y: targetScale, z: targetScale }, 500)
                .start();
        });
    }

    filterByTimeRange(startDate, endDate) {
        this.nodes.forEach(node => {
            const nodeDate = new Date(node.userData.created_at);
            const isInRange = nodeDate >= startDate && nodeDate <= endDate;
            const targetOpacity = isInRange ? 1.0 : 0.1;

            new TWEEN.Tween(node.material)
                .to({ opacity: targetOpacity }, 500)
                .start();
        });
    }

    getNodeCount() {
        return this.nodes.size;
    }

    getConnectionCount() {
        return this.connections.length;
    }

    focusOnNode(nodeId) {
        const node = this.nodes.get(nodeId);
        if (node) {
            new TWEEN.Tween(this.camera.position)
                .to({
                    x: node.position.x,
                    y: node.position.y + 30,
                    z: node.position.z + 50
                }, 1000)
                .easing(TWEEN.Easing.Quadratic.InOut)
                .start();
        }
    }

    highlightUploadedNodes(uploadedNodeIds) {
        // First, reset all nodes to normal state
        this.nodes.forEach(node => {
            new TWEEN.Tween(node.material)
                .to({ opacity: 0.6 }, 300)
                .start();

            new TWEEN.Tween(node.scale)
                .to({ x: 1.0, y: 1.0, z: 1.0 }, 300)
                .start();
        });

        // Then highlight uploaded nodes
        uploadedNodeIds.forEach(nodeId => {
            const node = this.nodes.get(nodeId);
            if (node) {
                // Make uploaded nodes more visible
                new TWEEN.Tween(node.material)
                    .to({ opacity: 1.0 }, 800)
                    .start();

                new TWEEN.Tween(node.scale)
                    .to({ x: 1.5, y: 1.5, z: 1.5 }, 800)
                    .easing(TWEEN.Easing.Elastic.Out)
                    .start();

                // Add pulsing effect
                this.addPulsingEffect(node);
            }
        });
    }

    addPulsingEffect(node) {
        let pulseDirection = 1;
        let currentScale = 1.5;

        const pulseAnimation = () => {
            if (!this.nodes.has(node.id)) return; // Stop if node was removed

            currentScale += pulseDirection * 0.1;

            if (currentScale >= 1.8 || currentScale <= 1.3) {
                pulseDirection *= -1;
            }

            node.scale.set(currentScale, currentScale, currentScale);

            // Continue pulsing for 5 seconds
            setTimeout(pulseAnimation, 100);
        };

        // Start pulsing and stop after 5 seconds
        pulseAnimation();
        setTimeout(() => {
            if (this.nodes.has(node.id)) {
                new TWEEN.Tween(node.scale)
                    .to({ x: 1.0, y: 1.0, z: 1.0 }, 500)
                    .start();
            }
        }, 5000);
    }
}