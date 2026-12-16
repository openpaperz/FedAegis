x = 10:10:200;
my = [1.81,1.51,1.30,1.16,1.04,0.96,0.89,0.84,0.79,0.75,0.72,0.69,0.66,0.64,0.62,0.60,0.59,0.58,0.57,0.55];
krum = [  1.880, 1.623, 1.439, 1.284, 1.171, 1.086, 1.010, 0.952, 0.897, 0.857, 0.831, 0.799, 0.775, 0.754, 0.732, 0.710, 0.698, 0.685, 0.670, 0.657 ];
user  = [  1.897, 1.662, 1.479, 1.330, 1.225, 1.158, 1.079, 1.039, 0.978, 0.924, 0.890, 0.857, 0.832, 0.823, 0.805, 0.785, 0.778, 0.771, 0.762, 0.756 ];
avg = [  1.885, 1.622, 1.430, 1.275, 1.170, 1.083, 1.009, 0.955, 0.902, 0.859, 0.827, 0.794, 0.768, 0.747, 0.727, 0.705, 0.691, 0.678, 0.662, 0.651 ];

mc = [62, 107, 7] / 255;
kc = [237, 177, 32] / 255;
uc = [126, 47, 142] / 255;
ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'BIT-FL');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

legend('Location', 'Best', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Training Loss', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.5, 1.71]); % Set the axis limits.
yticks(0.6:0.3:1.8); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/add_80_nonatt_train_mnist.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
